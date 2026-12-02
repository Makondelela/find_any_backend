import sys
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from main import Careers24BlockedError, Careers24Scraper


def test_parse_cards_does_not_require_optional_control_attributes():
    soup = BeautifulSoup(
        """
        <div class="job-card" data-id="123">
          <div class="job-card-left">
            <a href="/jobs/data-engineer-123"><h2>Data Engineer</h2></a>
            <ul><li>Cape Town</li><li>Job Type: Permanent</li></ul>
          </div>
          <div class="job-card-right">
            <i data-title="Example Company" data-location="Cape Town"></i>
          </div>
        </div>
        """,
        "html.parser",
    )

    jobs = Careers24Scraper.parse_cards(soup)

    assert len(jobs) == 1
    assert jobs[0]["title"] == "Data Engineer"
    assert jobs[0]["url"] == "https://www.careers24.com/jobs/data-engineer-123"
    assert jobs[0]["company"] == "Example Company"
    assert jobs[0]["location"] == "Cape Town"
    assert jobs[0]["job_type"] == "Permanent"


def test_parse_cards_still_accepts_control_attributes():
    soup = BeautifulSoup(
        """
        <div class="job-card" data-control="job-card" data-id="456">
          <a data-control="vacancy-title" href="/jobs/analyst-456">
            <h2>Data Analyst</h2>
          </a>
        </div>
        """,
        "html.parser",
    )

    jobs = Careers24Scraper.parse_cards(soup)

    assert len(jobs) == 1
    assert jobs[0]["title"] == "Data Analyst"


def test_blocked_scrape_reports_failure_without_overwriting_saved_jobs(tmp_path, monkeypatch):
    output = tmp_path / "careers24.json"
    previous_data = '{"jobs":[{"title":"Previously scraped job"}]}'
    output.write_text(previous_data, encoding="utf-8")

    def blocked_request(*args, **kwargs):
        raise Careers24BlockedError("Careers24 blocked the request with HTTP 403")

    monkeypatch.setattr(Careers24Scraper, "get_page", staticmethod(blocked_request))
    monkeypatch.setattr(Careers24Scraper, "OUTPUT", str(output))

    result = Careers24Scraper.run(["Data Engineer"])

    assert result["meta"]["failed"] is True
    assert "HTTP 403" in result["meta"]["error"]
    assert output.read_text(encoding="utf-8") == previous_data
