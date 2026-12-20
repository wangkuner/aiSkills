"""Regression tests using fictional, locally generated publication fixtures."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

import review_tools


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")


def write_pdf(path, lines):
    """Create a minimal one-page, text-bearing PDF without third-party dependencies."""
    contents = ["BT /F1 10 Tf 48 750 Td 14 TL"]
    for line in lines:
        escaped = line.replace("\\", "\\\\").replace("(", r"\(").replace(")", r"\)")
        contents.append(f"({escaped}) Tj T*")
    contents.append("ET")
    stream = "\n".join(contents).encode("ascii")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream",
    ]
    data = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(data))
        data.extend(f"{number} 0 obj\n".encode("ascii") + obj + b"\nendobj\n")
    position = len(data)
    data.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode("ascii"))
    for offset in offsets[1:]:
        data.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    data.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{position}\n%%EOF\n".encode("ascii"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def sample_papers(root):
    """Fictional corpus for offline scenario tests, not research sources."""
    write_pdf(root / "finite-difference.pdf", [
        "Fictional test publication: Finite differences for a diffusion benchmark",
        "Jane Smith (2023), Example Numerical Studies",
        "Objective: compare centered finite differences on a one-dimensional heat equation.",
        "Methods: uniform grid, 100 nodes, fixed timestep 0.001, single CPU.",
        "Results: relative L2 error 0.020 and runtime 0.8 s on the stated benchmark.",
        "Limitations: only one grid and hardware configuration tested.",
    ])
    write_pdf(root / "finite-element.pdf", [
        "Fictional test publication: Finite elements for a diffusion benchmark",
        "Alex Chen (2024), Example Numerical Studies",
        "Objective: evaluate a linear finite element diffusion solver.",
        "Methods: 200 elements, fixed timestep 0.0005, different CPU.",
        "Results: relative L2 error 0.010 and runtime 1.1 s on the stated benchmark.",
        "Limitations: no matched-resolution comparison or hardware normalization.",
    ])


def make_paper(pid, path, title, authors, year):
    return {
        "id": pid, "title": title, "authors": authors, "year": year,
        "venue": "Example Numerical Studies", "doi": None, "url": None,
        "entry_type": "article", "version": "test fixture",
        "publication_status": "fictional test", "metadata_status": "verified",
        "verified_from": f"{path}, page 1", "access": "full_text",
        "pdf_path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "study_id": None,
    }


def extraction(paper, statement):
    return {
        "paper_id": paper["id"], "source_sha256": paper["sha256"], "status": "complete",
        "sections_read": ["Methods", "Results", "Limitations"],
        "objective": "Evaluate diffusion solver", "methods": "As reported on page 1",
        "context": "Synthetic benchmark", "quality": "One benchmark",
        "limitations": ["No matched benchmark comparison"], "unavailable": ["CPU model"],
        "domain_details": {},
        "evidence": [{
            "id": "E0001", "kind": "reported_finding", "statement": statement,
            "locator": {"page_start": 1, "page_end": 1, "section": "Results",
                        "element": None, "abstract_only": False},
        }],
    }


class ReviewToolsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "review"
        self.corpus = Path(self.temp.name) / "supplied-corpus"
        sample_papers(self.corpus)
        self.papers = [
            make_paper("P0001", self.corpus / "finite-difference.pdf",
                       "Finite differences for a diffusion benchmark", ["Smith, Jane"], 2023),
            make_paper("P0002", self.corpus / "finite-element.pdf",
                       "Finite elements for a diffusion benchmark", ["Chen, Alex"], 2024),
        ]
        self.protocol = {
            "schema_version": 1, "mode": "local", "external_search_allowed": False,
            "question": "How do diffusion solver benchmarks compare?",
            "scope": "Supplied fictional corpus only", "inclusion_criteria": ["Diffusion solvers"],
            "exclusion_criteria": ["Unrelated topic"], "corpus_roots": [str(self.corpus)],
            "citation_style": "author-date", "created_at": "2026-01-01",
            "updated_at": "2026-01-01", "coverage_and_stopping": "Entire supplied corpus",
            "document": "literature-review.docx",
        }
        write_json(self.root / "protocol.json", self.protocol)
        write_json(self.root / "papers.json", self.papers)
        write_json(self.root / "screening.json", [
            {"paper_id": paper["id"], "stage": "full_text", "decision": "include",
             "reason": "Relevant benchmark", "duplicate_of": None}
            for paper in self.papers
        ])
        self.activity = {
            "id": "S0001", "date": "2026-01-01", "kind": "inventory", "provider": str(self.corpus),
            "query": "*.pdf", "filters": {}, "returned_count": 2, "retrieved_count": 2,
            "paper_ids": ["P0001", "P0002"], "notes": "Complete local corpus",
        }
        self.write_history([self.activity])

    def write_history(self, activities):
        (self.root / "search-history.jsonl").write_text(
            "".join(json.dumps(activity) + "\n" for activity in activities), encoding="utf-8")

    def run_tool(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, str(Path(review_tools.__file__).resolve()), *map(str, args)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def write_extractions(self):
        statements = ["L2 error 0.020, runtime 0.8 s", "L2 error 0.010, runtime 1.1 s"]
        for paper, statement in zip(self.papers, statements):
            write_json(self.root / "extractions" / f"{paper['id']}.json", extraction(paper, statement))

    def write_matrix(self):
        write_json(self.root / "evidence-matrix.json", [{
            "id": "C0001", "question": "Performance comparison",
            "statement": "Reported results use different resolutions, timesteps and CPUs.",
            "scope": "These two benchmark conditions", "kind": "comparison",
            "links": [{"paper_id": p["id"], "evidence_id": "E0001", "relation": "context"}
                      for p in self.papers],
            "gap_search_ids": [],
        }])

    def test_inventory_detects_identical_files_and_html(self):
        original = self.corpus / "finite-difference.pdf"
        (self.corpus / "copy.PDF").write_bytes(original.read_bytes())
        (self.corpus / "fake.pdf").write_text("<html>login</html>", encoding="utf-8")
        result = json.loads(self.run_tool("inventory", self.corpus, expected=1).stdout)
        self.assertEqual(len(result["files"]), 4)
        self.assertEqual(set(result["identical_pdf_groups"][0]), {"copy.PDF", "finite-difference.pdf"})
        self.assertEqual(result["errors"][0]["path"], "fake.pdf")
        self.assertEqual(original.read_bytes(), (self.corpus / "copy.PDF").read_bytes())

    def test_local_review_resume_and_final_checks(self):
        self.run_tool("check", self.root, "--stage", "screening")
        completed = self.root / "extractions" / "P0001.json"
        write_json(completed, extraction(self.papers[0], "L2 error 0.020"))
        previous = completed.read_bytes()
        failure = self.run_tool("check", self.root, "--stage", "extraction", expected=1)
        self.assertIn("P0002: missing extraction", failure.stderr)
        write_json(self.root / "extractions" / "P0002.json", extraction(self.papers[1], "L2 error 0.010"))
        self.run_tool("check", self.root, "--stage", "extraction")
        self.assertEqual(completed.read_bytes(), previous)
        self.write_matrix()
        self.run_tool("check", self.root, "--stage", "synthesis")
        self.run_tool("bibtex", self.root)
        bib = (self.root / "references.bib").read_text(encoding="utf-8")
        self.assertIn("@article{P0001,", bib)
        self.assertIn("author = {Smith, Jane}", bib)
        # Minimal package fixture for structural verification only, not a rendered review.
        with zipfile.ZipFile(self.root / "literature-review.docx", "w") as archive:
            archive.writestr("[Content_Types].xml", "<Types/>")
            archive.writestr("word/document.xml", "<document/>")
        write_json(self.root / "verification.json", {
            "date": "2026-01-01", "cited_paper_ids": ["P0001", "P0002"],
            "checks": [{"area": area, "status": "pass", "details": "Structural fixture"}
                       for area in ("coverage", "bibliography", "extraction", "scientific", "citations", "document")],
        })
        self.run_tool("check", self.root, "--stage", "final")
        (self.root / "references.bib").write_text("stale", encoding="utf-8")
        self.assertIn("BibTeX is stale", self.run_tool("check", self.root, "--stage", "final", expected=1).stderr)

    def test_stale_source_and_stale_extraction(self):
        self.write_extractions()
        path = Path(self.papers[0]["pdf_path"])
        path.write_bytes(path.read_bytes() + b"\n")
        self.assertIn("source PDF changed", self.run_tool("check", self.root, "--stage", "screening", expected=1).stderr)
        self.papers[0]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        write_json(self.root / "papers.json", self.papers)
        self.assertIn("fingerprint is stale", self.run_tool("check", self.root, "--stage", "extraction", expected=1).stderr)

    def test_duplicate_doi_and_search_restrictions(self):
        self.papers[0]["doi"] = "https://doi.org/10.1234/example"
        self.papers[1]["doi"] = "DOI:10.1234/EXAMPLE"
        write_json(self.root / "papers.json", self.papers)
        self.assertIn("duplicate included DOI", self.run_tool("check", self.root, "--stage", "screening", expected=1).stderr)
        self.papers[1]["doi"] = None
        write_json(self.root / "papers.json", self.papers)
        external = dict(self.activity, id="S0002", kind="keyword", provider="Scholarly index", query="diffusion")
        self.write_history([self.activity, external])
        self.assertIn("external activity conflicts", self.run_tool("check", self.root, "--stage", "screening", expected=1).stderr)
        self.protocol.update(mode="hybrid", external_search_allowed=True)
        write_json(self.root / "protocol.json", self.protocol)
        self.run_tool("check", self.root, "--stage", "screening")

    def test_invalid_locator_and_evidence_link(self):
        self.write_extractions()
        record = extraction(self.papers[0], "L2 error 0.020")
        record["evidence"][0]["locator"]["page_start"] = 0
        write_json(self.root / "extractions" / "P0001.json", record)
        self.assertIn("page range required", self.run_tool("check", self.root, "--stage", "extraction", expected=1).stderr)
        self.write_extractions()
        self.write_matrix()
        matrix_path = self.root / "evidence-matrix.json"
        matrix = review_tools.read_json(matrix_path)
        matrix[0]["links"][0]["evidence_id"] = "E9999"
        write_json(matrix_path, matrix)
        self.assertIn("unknown evidence link", self.run_tool("check", self.root, "--stage", "synthesis", expected=1).stderr)

    def test_remote_full_text_without_local_copy(self):
        self.papers[0].update(access="remote_full_text", pdf_path=None, sha256=None,
                              url="https://example.test/paper.pdf", notes="Viewer readable; download blocked")
        write_json(self.root / "papers.json", self.papers)
        self.write_extractions()
        failure = self.run_tool("check", self.root, "--stage", "extraction", expected=1)
        self.assertIn("Remote full text conflicts", failure.stderr)
        self.protocol.update(mode="hybrid", external_search_allowed=True)
        write_json(self.root / "protocol.json", self.protocol)
        self.run_tool("check", self.root, "--stage", "extraction")
    def test_limited_abstract_and_gap(self):
        self.papers[0].update(access="abstract_only", pdf_path=None, sha256=None)
        write_json(self.root / "papers.json", self.papers)
        self.write_extractions()
        item = extraction(self.papers[0], "Abstract reports a diffusion benchmark")
        item["status"] = "limited"
        item["sections_read"] = ["Abstract"]
        item["evidence"][0]["locator"] = {
            "page_start": None, "page_end": None, "section": "Abstract",
            "element": None, "abstract_only": True,
        }
        write_json(self.root / "extractions" / "P0001.json", item)
        self.write_matrix()
        matrix_path = self.root / "evidence-matrix.json"
        matrix = review_tools.read_json(matrix_path)
        matrix[0]["kind"] = "gap"
        matrix[0]["scope"] = "Only the supplied fixture corpus"
        matrix[0]["gap_search_limitation"] = "External search prohibited"
        write_json(matrix_path, matrix)
        self.run_tool("check", self.root, "--stage", "synthesis")


if __name__ == "__main__":
    unittest.main()
