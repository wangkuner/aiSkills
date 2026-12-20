#!/usr/bin/env python3
"""Network-free inventory, BibTeX export, and structural review checks."""

import argparse
import hashlib
import json
import re
import sys
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path


STAGES = ("screening", "extraction", "synthesis", "final")
ENTRY_TYPES = {
    "article", "inproceedings", "book", "incollection",
    "phdthesis", "mastersthesis", "techreport", "misc",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    with path.open(encoding="utf-8-sig") as stream:
        return json.load(stream)


def read_history(path):
    with path.open(encoding="utf-8-sig") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def text(value):
    return isinstance(value, str) and bool(value.strip())


def string_list(value):
    return isinstance(value, list) and all(text(item) for item in value)


def integer(value):
    return type(value) is int


def iso_date(value):
    if not text(value):
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def index_records(records, field, prefix):
    require(isinstance(records, list), f"{field} records must be an array")
    result = {}
    for record in records:
        require(isinstance(record, dict), f"Invalid {field} record")
        key = record.get(field)
        require(
            isinstance(key, str) and re.fullmatch(prefix + r"[0-9]{4,}", key),
            f"Invalid {field}: {key!r}",
        )
        require(key not in result, f"Duplicate {field}: {key}")
        result[key] = record
    return result


def file_fingerprint(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        head = stream.read(1024)
        digest.update(head)
        size = len(head)
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
            size += len(chunk)
    return size, digest.hexdigest(), b"%PDF-" in head


def inventory(root):
    require(root.is_dir(), f"PDF directory does not exist: {root}")
    files = []
    errors = []
    groups = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() != ".pdf":
            continue
        name = path.relative_to(root).as_posix()
        try:
            size, sha, pdf_header = file_fingerprint(path)
            files.append({
                "path": name, "size_bytes": size, "sha256": sha,
                "pdf_header": pdf_header,
            })
            if pdf_header:
                groups.setdefault(sha, []).append(name)
            else:
                errors.append({"path": name, "error": "Missing PDF header"})
        except OSError as error:
            errors.append({"path": name, "error": str(error)})
    return {
        "root": str(root.resolve()), "files": files, "errors": errors,
        "identical_pdf_groups": [paths for paths in groups.values() if len(paths) > 1],
    }


def normalized_doi(value):
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", value.strip(),
                  flags=re.IGNORECASE).lower()


def check_protocol(root):
    protocol = read_json(root / "protocol.json")
    require(protocol.get("schema_version") == 1, "Unsupported protocol schema_version")
    require(protocol.get("mode") in {"discovery", "local", "hybrid"}, "Invalid mode")
    require(type(protocol.get("external_search_allowed")) is bool, "Search permission missing")
    for field in ("question", "scope", "citation_style", "created_at", "updated_at",
                  "coverage_and_stopping", "document"):
        require(text(protocol.get(field)), f"Protocol field missing: {field}")
    for field in ("created_at", "updated_at"):
        require(iso_date(protocol[field]), f"Protocol {field} is not an ISO date/time")
    for field in ("inclusion_criteria", "exclusion_criteria", "corpus_roots"):
        require(string_list(protocol.get(field)), f"Invalid protocol field: {field}")
    require(bool(protocol["inclusion_criteria"]), "Inclusion criteria are empty")
    document = Path(protocol["document"])
    require(not document.is_absolute() and ".." not in document.parts
            and document.suffix.lower() == ".docx", "Document must be a workspace-relative DOCX")
    return protocol


def check_history(root, protocol, papers):
    history = index_records(read_history(root / "search-history.jsonl"), "id", "S")
    require(bool(history), "No executed search or inventory activities recorded")
    recorded_papers = set()
    for key, entry in history.items():
        for field in ("date", "provider", "query"):
            require(text(entry.get(field)), f"{key}: missing {field}")
        require(iso_date(entry["date"]), f"{key}: date is not ISO formatted")
        require(entry.get("kind") in {"keyword", "backward", "forward", "targeted", "metadata", "inventory"},
                f"{key}: invalid activity kind")
        if not protocol["external_search_allowed"]:
            require(entry["kind"] == "inventory", f"{key}: external activity conflicts with protocol")
        if protocol["mode"] == "local":
            require(entry["kind"] in {"inventory", "metadata"}, f"{key}: literature discovery requires hybrid mode")
        require(isinstance(entry.get("filters"), dict), f"{key}: filters must be an object")
        require(isinstance(entry.get("notes"), str), f"{key}: notes missing")
        for field in ("returned_count", "retrieved_count"):
            count = entry.get(field)
            require((field == "returned_count" and count is None) or
                    (integer(count) and count >= 0), f"{key}: invalid {field}")
        ids = entry.get("paper_ids")
        require(string_list(ids) and all(pid in papers for pid in ids), f"{key}: unknown paper ID")
        recorded_papers.update(ids)
    require(recorded_papers == papers.keys(), f"Candidates missing from search/inventory history: {sorted(papers.keys() - recorded_papers)}")
    return history


def check_catalog(root):
    papers = index_records(read_json(root / "papers.json"), "id", "P")
    decisions = index_records(read_json(root / "screening.json"), "paper_id", "P")
    require(papers.keys() == decisions.keys(), "Each paper needs exactly one screening decision")
    included = {}
    seen_dois = {}
    seen_hashes = {}
    for pid, paper in papers.items():
        decision = decisions[pid]
        require(decision.get("stage") in {"title_abstract", "full_text"}, f"{pid}: invalid screening stage")
        require(decision.get("decision") in {"include", "exclude", "pending"}, f"{pid}: invalid decision")
        require(text(decision.get("reason")), f"{pid}: screening reason missing")
        duplicate = decision.get("duplicate_of")
        if duplicate is not None:
            require(duplicate in papers and duplicate != pid and decision["decision"] == "exclude",
                    f"{pid}: invalid duplicate reference")
            require(decisions[duplicate].get("duplicate_of") is None, f"{pid}: duplicate must point to retained record")
        require(text(paper.get("title")), f"{pid}: title missing")
        require(string_list(paper.get("authors")), f"{pid}: authors must be an array of names")
        year = paper.get("year")
        require(year is None or (integer(year) and year > 0), f"{pid}: invalid year")
        for field in ("venue", "doi", "url", "verified_from", "pdf_path", "sha256", "study_id"):
            require(field in paper and (paper[field] is None or text(paper[field])),
                    f"{pid}: invalid {field}")
        require(paper.get("entry_type") in ENTRY_TYPES, f"{pid}: unsupported BibTeX entry_type")
        for field in ("version", "publication_status"):
            require(text(paper.get(field)), f"{pid}: missing {field}")
        require(paper.get("metadata_status") in {"verified", "partial", "pending"}, f"{pid}: invalid metadata_status")
        require(paper.get("access") in {"full_text", "partial_text", "remote_full_text", "abstract_only", "unavailable", "pending"},
                f"{pid}: invalid access")
        if decision["decision"] != "include":
            continue
        require(text(paper["verified_from"]) and paper["metadata_status"] != "pending",
                f"{pid}: included paper lacks bibliographic verification")
        if paper["metadata_status"] == "verified":
            require(bool(paper["authors"]) and year is not None, f"{pid}: verified authors/year missing")
        require(paper["access"] in {"full_text", "partial_text", "remote_full_text", "abstract_only"},
                f"{pid}: included paper has no usable evidence")
        doi = paper["doi"]
        if doi:
            canonical = normalized_doi(doi)
            require(re.fullmatch(r"10\.\d{4,}/\S+", canonical), f"{pid}: invalid DOI")
            require(canonical not in seen_dois, f"{pid}: duplicate included DOI of {seen_dois.get(canonical)}")
            seen_dois[canonical] = pid
        if paper["access"] in {"remote_full_text", "abstract_only"}:
            require(paper["pdf_path"] is None and paper["sha256"] is None,
                    f"{pid}: source without a local PDF must not claim a local fingerprint")
            if paper["access"] == "remote_full_text":
                require(text(paper["url"]) and text(paper.get("notes")), f"{pid}: remote PDF URL and retrieval limitation required")
        else:
            require(text(paper["pdf_path"]) and text(paper["sha256"]), f"{pid}: PDF path/hash missing")
            _, actual_hash, pdf_header = file_fingerprint(root / paper["pdf_path"])
            require(pdf_header, f"{pid}: missing PDF header")
            require(actual_hash == paper["sha256"], f"{pid}: source PDF changed; reverify and re-extract")
            require(actual_hash not in seen_hashes, f"{pid}: identical included PDF of {seen_hashes.get(actual_hash)}")
            seen_hashes[actual_hash] = pid
        included[pid] = paper
    return papers, included


def check_extractions(root, included):
    require(bool(included), "No included publications available for extraction")
    extracted = {}
    for pid, paper in included.items():
        path = root / "extractions" / f"{pid}.json"
        require(path.is_file(), f"{pid}: missing extraction; resume reading")
        record = read_json(path)
        require(record.get("paper_id") == pid, f"{pid}: extraction has wrong paper ID")
        require("source_sha256" in record and record["source_sha256"] == paper["sha256"],
                f"{pid}: extraction fingerprint is stale")
        require(record.get("status") in {"complete", "limited"}, f"{pid}: invalid extraction status")
        for field in ("sections_read", "limitations", "unavailable"):
            require(string_list(record.get(field)), f"{pid}: invalid extraction {field}")
        for field in ("objective", "methods", "context", "quality"):
            require(field in record and (record[field] is None or text(record[field])),
                    f"{pid}: invalid extraction {field}")
        require(isinstance(record.get("domain_details"), dict), f"{pid}: invalid domain_details")
        require(record["status"] == "limited" or paper["access"] in {"full_text", "remote_full_text"}, f"{pid}: partial evidence marked complete")
        if record["status"] == "limited":
            require(bool(record["limitations"]), f"{pid}: limited extraction lacks explanation")
        if record["status"] == "complete":
            require(bool(record["sections_read"]), f"{pid}: complete extraction has no sections read")
        evidence = index_records(record.get("evidence"), "id", "E")
        require(bool(evidence) or record["status"] == "limited", f"{pid}: complete extraction has no evidence")
        for eid, entry in evidence.items():
            label = f"{pid}/{eid}"
            require(entry.get("kind") in {"reported_finding", "author_interpretation", "reviewer_interpretation", "method"},
                    f"{label}: invalid evidence kind")
            require(text(entry.get("statement")), f"{label}: empty evidence statement")
            locator = entry.get("locator")
            require(isinstance(locator, dict), f"{label}: locator missing")
            require(type(locator.get("abstract_only")) is bool, f"{label}: abstract-only flag missing")
            for field in ("section", "element"):
                require(field in locator and (locator[field] is None or text(locator[field])),
                        f"{label}: invalid locator {field}")
            require("page_start" in locator and "page_end" in locator, f"{label}: page fields missing")
            start, end = locator["page_start"], locator["page_end"]
            if locator["abstract_only"]:
                require(paper["access"] == "abstract_only" and start is None and end is None
                        and locator["section"] == "Abstract", f"{label}: invalid abstract locator")
            else:
                require(paper["access"] != "abstract_only" and integer(start) and integer(end)
                        and 1 <= start <= end, f"{label}: physical PDF page range required")
        extracted[pid] = evidence
    return extracted


def check_matrix(root, extracted, history, protocol):
    claims = index_records(read_json(root / "evidence-matrix.json"), "id", "C")
    require(bool(claims), "Evidence matrix has no claims")
    for cid, claim in claims.items():
        for field in ("question", "statement", "scope"):
            require(text(claim.get(field)), f"{cid}: missing {field}")
        require(claim.get("kind") in {"finding", "comparison", "interpretation", "gap"},
                f"{cid}: invalid claim kind")
        links = claim.get("links")
        require(isinstance(links, list) and bool(links), f"{cid}: no evidence links")
        for link in links:
            pid, eid = link.get("paper_id"), link.get("evidence_id")
            require(pid in extracted and eid in extracted[pid], f"{cid}: unknown evidence link {pid}/{eid}")
            require(link.get("relation") in {"supports", "contradicts", "context"}, f"{cid}: invalid evidence relation")
        searches = claim.get("gap_search_ids")
        require(string_list(searches) and all(sid in history and history[sid]["kind"] == "targeted" for sid in searches),
                f"{cid}: unknown or non-targeted gap search")
        if claim["kind"] == "gap" and not searches:
            require(text(claim.get("gap_search_limitation")), f"{cid}: explain why gap search was unavailable")
        require(claim["kind"] == "gap" or not searches, f"{cid}: gap search attached to non-gap claim")
        require(protocol["external_search_allowed"] or not searches, f"{cid}: gap search conflicts with protocol")
    return claims


def bib_escape(value):
    replacements = {
        "\\": r"\textbackslash{}", "{": r"\{", "}": r"\}",
        "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
        "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(char, char) for char in " ".join(str(value).split()))


def bibtex(included):
    entries = []
    venue_fields = {
        "article": "journal", "inproceedings": "booktitle", "incollection": "booktitle",
        "book": "publisher", "phdthesis": "school", "mastersthesis": "school",
        "techreport": "institution", "misc": "howpublished",
    }
    for pid, paper in sorted(included.items()):
        kind = paper["entry_type"]
        fields = {"title": "{" + bib_escape(paper["title"]) + "}"}
        if paper["authors"]:
            fields["author"] = " and ".join(bib_escape(name) for name in paper["authors"])
        if paper["year"] is not None:
            fields["year"] = str(paper["year"])
        if paper["venue"]:
            fields[venue_fields[kind]] = bib_escape(paper["venue"])
        for key, source in (("volume", "volume"), ("number", "issue"), ("pages", "pages"),
                            ("publisher", "publisher")):
            if text(paper.get(source)):
                fields[key] = bib_escape(paper[source])
        for key in ("doi", "url"):
            if paper[key]:
                value = normalized_doi(paper[key]) if key == "doi" else paper[key].strip()
                require(not re.search(r"[{}\\\r\n]", value), f"{pid}: invalid {key} for BibTeX")
                fields[key] = value
        lines = [f"@{kind}{{{pid},"]
        lines.extend(f"  {key} = {{{value}}}," for key, value in fields.items())
        lines.append("}")
        entries.append("\n".join(lines))
    return "\n\n".join(entries) + "\n" if entries else ""


def check_final(root, protocol, included):
    expected = bibtex(included)
    require((root / "references.bib").read_text(encoding="utf-8-sig") == expected,
            "BibTeX is stale or differs from verified included metadata; rerun bibtex")
    report = read_json(root / "verification.json")
    require(iso_date(report.get("date")), "Missing or invalid verification date")
    cited = report.get("cited_paper_ids")
    require(string_list(cited) and bool(cited) and len(cited) == len(set(cited))
            and set(cited) <= included.keys(), "Invalid cited paper IDs in verification report")
    areas = {}
    for entry in report.get("checks", []):
        area = entry.get("area")
        require(text(area) and area not in areas, f"Invalid verification area: {area}")
        require(entry.get("status") in {"pass", "fail", "limited"} and text(entry.get("details")),
                f"Verification {area}: missing status/details")
        areas[area] = entry["status"]
    required = {"coverage", "bibliography", "extraction", "scientific", "citations", "document"}
    require(required <= areas.keys(), f"Missing verification checks: {sorted(required - areas.keys())}")
    require("fail" not in areas.values(), "Verification report contains unresolved failures")
    document = root / protocol["document"]
    with zipfile.ZipFile(document) as archive:
        require("word/document.xml" in archive.namelist() and "[Content_Types].xml" in archive.namelist(),
                "Output is not a DOCX package")
        require(archive.testzip() is None, "Corrupt DOCX package")


def check(root, stage):
    protocol = check_protocol(root)
    papers, included = check_catalog(root)
    history = check_history(root, protocol, papers)
    if protocol["mode"] == "local" or not protocol["external_search_allowed"]:
        require(all(p["access"] != "remote_full_text" for p in included.values()),
                "Remote full text conflicts with the local or search-restricted corpus")
    if stage == "screening":
        return
    extracted = check_extractions(root, included)
    if stage == "extraction":
        return
    check_matrix(root, extracted, history, protocol)
    if stage == "final":
        check_final(root, protocol, included)


def write_bibtex(destination, content):
    # Replace a finished export so an interrupted write does not truncate it.
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=destination.parent, delete=False
        ) as stream:
            temp_path = Path(stream.name)
            stream.write(content)
        temp_path.replace(destination)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    scanner = subparsers.add_parser("inventory", help="Inspect PDF files without changing them")
    scanner.add_argument("directory", type=Path)
    checker = subparsers.add_parser("check", help="Check staged records and source fingerprints")
    checker.add_argument("workspace", type=Path)
    checker.add_argument("--stage", choices=STAGES, default="final")
    exporter = subparsers.add_parser("bibtex", help="Export included verified bibliographic records")
    exporter.add_argument("workspace", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "inventory":
            result = inventory(args.directory)
            print(json.dumps(result, indent=2))
            return int(bool(result["errors"]))
        if args.command == "bibtex":
            _, included = check_catalog(args.workspace)
            destination = args.workspace / "references.bib"
            content = bibtex(included)
            write_bibtex(destination, content)
            print(f"Wrote {len(included)} entries to {destination}")
        else:
            check(args.workspace, args.stage)
            print(f"{args.stage}: structural checks passed")
        return 0
    except (OSError, ValueError, TypeError, KeyError, AttributeError, zipfile.BadZipFile) as error:
        print(f"Review check failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
