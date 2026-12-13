# Summarize compact detect-pdf JSON without jq, Python, or Node.
# The filter fails closed when JSON or required routing fields are invalid.

{
    document = document $0
}

END {
    if (!json_valid(document)) {
        fail("invalid detector JSON")
    }

    if (has_field("error")) {
        detector_error = field_value("error")
        if (detector_error == "") {
            detector_error = "detector returned an error field"
        }
        fail(detector_error)
    }

    pdf_type = field_value("pdf_type")
    if (pdf_type != "text_based" && pdf_type != "scanned" &&
        pdf_type != "image_based" && pdf_type != "mixed") {
        fail("missing or unknown pdf_type")
    }

    page_count = field_value("page_count")
    if (page_count !~ /^[0-9]+$/) {
        fail("missing or invalid page_count")
    }

    if (!has_array("pages_needing_ocr")) {
        fail("missing pages_needing_ocr")
    }

    ocr_page_values = array_value("pages_needing_ocr")
    ocr_count = validate_page_list(ocr_page_values, page_count)

    print_field("pdf_type")
    print_field("page_count")
    print_field("confidence")
    print_field("ocr_recommended")
    printf "ocr_pages=%d\n", ocr_count

    if (ocr_count > 0) {
        printf "ocr_span=%s-%s\n", first_ocr_page, last_ocr_page
        printf "ocr_contiguous=%s\n", ocr_is_contiguous ? "true" : "false"
        if (ocr_count <= 32) {
            printf "ocr_page_list=%s\n", clean(ocr_page_values)
        }
    }

    reason_list = collect_reasons()
    if (reason_list != "") {
        printf "ocr_reasons=%s\n", reason_list
    }

    print_field("is_complex")
    print_array_count("pages_with_tables", "table_pages")
    print_array_count("pages_with_columns", "column_pages")
    print_field("detection_time_ms")
}

function fail(message) {
    printf "summary_error=%s\n", message
    exit 1
}

function has_field(name) {
    return index(document, "\"" name "\":") != 0
}

function has_array(name) {
    return index(document, "\"" name "\":[") != 0
}

function field_value(name, marker, position, tail, delimiter, result) {
    marker = "\"" name "\":"
    position = index(document, marker)
    if (position == 0) {
        return ""
    }

    tail = substr(document, position + length(marker))
    if (substr(tail, 1, 1) == "\"") {
        tail = substr(tail, 2)
        delimiter = index(tail, "\"")
        if (delimiter == 0) {
            return ""
        }
        return substr(tail, 1, delimiter - 1)
    }

    delimiter = match(tail, /[,}]/)
    if (delimiter == 0) {
        result = tail
    } else {
        result = substr(tail, 1, delimiter - 1)
    }
    return clean(result)
}

function array_value(name, marker, position, tail, delimiter) {
    marker = "\"" name "\":["
    position = index(document, marker)
    if (position == 0) {
        return ""
    }

    tail = substr(document, position + length(marker))
    delimiter = index(tail, "]")
    if (delimiter == 0) {
        return ""
    }
    return substr(tail, 1, delimiter - 1)
}

function clean(value) {
    gsub(/[[:space:]]/, "", value)
    return value
}

function count_values(values, compact, parts) {
    compact = clean(values)
    if (compact == "") {
        return 0
    }
    return split(compact, parts, ",")
}

function validate_page_list(values, total_pages, compact, parts, count,
                            index_, page_number, previous_page) {
    compact = clean(values)
    first_ocr_page = ""
    last_ocr_page = ""
    ocr_is_contiguous = 1

    if (compact == "") {
        return 0
    }

    count = split(compact, parts, ",")
    for (index_ = 1; index_ <= count; index_++) {
        if (parts[index_] !~ /^[0-9]+$/) {
            fail("invalid pages_needing_ocr")
        }
        page_number = parts[index_] + 0
        if (page_number < 1 || page_number > total_pages + 0) {
            fail("pages_needing_ocr page " page_number \
                " is outside page_count " total_pages)
        }
        if (index_ > 1 && page_number <= previous_page) {
            fail("pages_needing_ocr is not strictly increasing")
        }
        if (index_ > 1 && page_number != previous_page + 1) {
            ocr_is_contiguous = 0
        }
        if (index_ == 1) {
            first_ocr_page = page_number
        }
        last_ocr_page = page_number
        previous_page = page_number
    }
    return count
}

function print_field(name, value) {
    value = field_value(name)
    if (value != "") {
        printf "%s=%s\n", name, value
    }
}

function print_array_count(source_name, output_name, values) {
    if (!has_array(source_name)) {
        return
    }
    values = array_value(source_name)
    printf "%s=%d\n", output_name, count_values(values)
}

function collect_reasons(remaining, marker, position, delimiter, group,
                         reason_count, reasons, reason, seen, output, index_) {
    remaining = document
    marker = "\"reasons\":["

    while ((position = index(remaining, marker)) != 0) {
        remaining = substr(remaining, position + length(marker))
        delimiter = index(remaining, "]")
        if (delimiter == 0) {
            break
        }

        group = substr(remaining, 1, delimiter - 1)
        gsub(/\"/, "", group)
        group = clean(group)
        reason_count = split(group, reasons, ",")
        for (index_ = 1; index_ <= reason_count; index_++) {
            reason = reasons[index_]
            if (reason != "" && !seen[reason]) {
                seen[reason] = 1
                output = output == "" ? reason : output "," reason
            }
        }
        remaining = substr(remaining, delimiter + 1)
    }
    return output
}

# Minimal recursive-descent JSON validator. It validates the complete document;
# field extraction above intentionally remains limited to serde_json's compact
# object form emitted by detect-pdf.
function json_valid(value) {
    json_text = value
    json_length = length(json_text)
    json_position = 1
    json_failure = 0

    json_skip_space()
    if (substr(json_text, json_position, 1) != "{") {
        return 0
    }
    if (!json_parse_value()) {
        return 0
    }
    json_skip_space()
    return !json_failure && json_position > json_length
}

function json_skip_space(character) {
    while (json_position <= json_length) {
        character = substr(json_text, json_position, 1)
        if (character !~ /[[:space:]]/) {
            break
        }
        json_position++
    }
}

function json_parse_value(character) {
    json_skip_space()
    character = substr(json_text, json_position, 1)

    if (character == "{") {
        return json_parse_object()
    }
    if (character == "[") {
        return json_parse_array()
    }
    if (character == "\"") {
        return json_parse_string()
    }
    if (character == "-" || character ~ /[0-9]/) {
        return json_parse_number()
    }
    if (substr(json_text, json_position, 4) == "true") {
        json_position += 4
        return 1
    }
    if (substr(json_text, json_position, 5) == "false") {
        json_position += 5
        return 1
    }
    if (substr(json_text, json_position, 4) == "null") {
        json_position += 4
        return 1
    }
    return json_reject()
}

function json_parse_object(character) {
    json_position++
    json_skip_space()
    if (substr(json_text, json_position, 1) == "}") {
        json_position++
        return 1
    }

    while (json_position <= json_length) {
        if (!json_parse_string()) {
            return 0
        }
        json_skip_space()
        if (substr(json_text, json_position, 1) != ":") {
            return json_reject()
        }
        json_position++
        if (!json_parse_value()) {
            return 0
        }
        json_skip_space()
        character = substr(json_text, json_position, 1)
        if (character == "}") {
            json_position++
            return 1
        }
        if (character != ",") {
            return json_reject()
        }
        json_position++
        json_skip_space()
    }
    return json_reject()
}

function json_parse_array(character) {
    json_position++
    json_skip_space()
    if (substr(json_text, json_position, 1) == "]") {
        json_position++
        return 1
    }

    while (json_position <= json_length) {
        if (!json_parse_value()) {
            return 0
        }
        json_skip_space()
        character = substr(json_text, json_position, 1)
        if (character == "]") {
            json_position++
            return 1
        }
        if (character != ",") {
            return json_reject()
        }
        json_position++
    }
    return json_reject()
}

function json_parse_string(character, escape, index_) {
    if (substr(json_text, json_position, 1) != "\"") {
        return json_reject()
    }
    json_position++

    while (json_position <= json_length) {
        character = substr(json_text, json_position, 1)
        if (character == "\"") {
            json_position++
            return 1
        }
        if (character == "\\") {
            json_position++
            escape = substr(json_text, json_position, 1)
            if (escape == "u") {
                for (index_ = 1; index_ <= 4; index_++) {
                    json_position++
                    character = substr(json_text, json_position, 1)
                    if (index("0123456789abcdefABCDEF", character) == 0) {
                        return json_reject()
                    }
                }
                json_position++
                continue
            }
            if (escape != "\"" && escape != "\\" && escape != "/" &&
                escape != "b" && escape != "f" && escape != "n" &&
                escape != "r" && escape != "t") {
                return json_reject()
            }
            json_position++
            continue
        }
        if (character ~ /[[:cntrl:]]/) {
            return json_reject()
        }
        json_position++
    }
    return json_reject()
}

function json_parse_number(character) {
    character = substr(json_text, json_position, 1)
    if (character == "-") {
        json_position++
        character = substr(json_text, json_position, 1)
    }

    if (character == "0") {
        json_position++
    } else if (character ~ /[1-9]/) {
        while (substr(json_text, json_position, 1) ~ /[0-9]/) {
            json_position++
        }
    } else {
        return json_reject()
    }

    if (substr(json_text, json_position, 1) == ".") {
        json_position++
        if (substr(json_text, json_position, 1) !~ /[0-9]/) {
            return json_reject()
        }
        while (substr(json_text, json_position, 1) ~ /[0-9]/) {
            json_position++
        }
    }

    character = substr(json_text, json_position, 1)
    if (character == "e" || character == "E") {
        json_position++
        character = substr(json_text, json_position, 1)
        if (character == "+" || character == "-") {
            json_position++
        }
        if (substr(json_text, json_position, 1) !~ /[0-9]/) {
            return json_reject()
        }
        while (substr(json_text, json_position, 1) ~ /[0-9]/) {
            json_position++
        }
    }
    return 1
}

function json_reject() {
    json_failure = 1
    return 0
}
