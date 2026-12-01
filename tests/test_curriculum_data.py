"""학과 이수체계도(2026, 사용자가 준 표)와 data/curriculum CSV가 일치하는지 확인한다."""

from core import curriculum as cur

# 이수체계도의 과목 → 개설 학기 (공통실무 칸의 자유교과목·현장실습·산업의료원·융합창업종합설계는 제외)
# 문제해결1~4, 데이터통신은 팀 결정으로 제외 (2026-12-01)
CHART = {
    "컴퓨터공학입문과파이썬": "1-1", "프로그래밍입문": "1-2",
    "자료구조": "2-1", "데이터사이언스기초": "2-1", "웹프로그래밍": "2-1",
    "객체지향프로그래밍1": "2-1", "리눅스시스템프로그래밍": "2-1",
    "이산수학": "2-2", "알고리즘": "2-2", "데이터분석": "2-2", "게임프로그래밍": "2-2",
    "객체지향프로그래밍2": "2-2", "컴퓨터구조": "2-2",
    "시스템분석및설계": "3-1", "프로그래밍언어": "3-1", "머신러닝": "3-1",
    "피지컬컴퓨팅": "3-1", "컴퓨터네트워크": "3-1",
    "소프트웨어공학": "3-2", "데이터베이스": "3-2", "딥러닝": "3-2", "컴퓨터그래픽스": "3-2",
    "융합소프트웨어프로젝트": "3-2", "지능형네트워크설계": "3-2", "운영체제": "3-2",
    "디지털영상처리": "4-1", "융합소프트웨어종합설계1": "4-1", "네트워크보안": "4-1", "IoT프로그래밍": "4-1",
    "멀티미디어공학": "4-2", "융합소프트웨어종합설계2": "4-2",
}
# 이수체계도에서 굵은 테두리(필수과목)
REQUIRED = {"컴퓨터네트워크", "소프트웨어공학", "융합소프트웨어종합설계1", "융합소프트웨어종합설계2"}


def _by_name():
    return {c["course"]: c for c in cur.courses().values()}


def test_catalog_matches_chart():
    got = {name: c["term"] for name, c in _by_name().items()}
    assert got == CHART


def test_course_ids_unique():
    rows = cur._read("courses.csv")
    ids = [r["course_id"] for r in rows]
    assert len(ids) == len(set(ids))


def test_terms_are_real_semesters():
    assert {c["term"] for c in cur.courses().values()} <= set(cur.TERMS)


def test_required_marks_follow_chart():
    marked = {name for name, c in _by_name().items() if "전공필수" in c.get("note", "")}
    assert marked == REQUIRED


def test_new_cert_links():
    gigi = {c["course"] for c in cur.cert_plan("정보처리기사")}
    assert "객체지향프로그래밍2" in gigi
    assert [c["course"] for c in cur.cert_plan("ADsP")] == ["데이터사이언스기초", "데이터분석", "머신러닝"]


def test_excluded_courses_are_gone():
    names = set(_by_name())
    assert not any(n.startswith("문제해결") for n in names) and "데이터통신" not in names
    assert all(r["course_id"] in cur.courses() for r in cur.cert_course_rows())   # 지운 과목을 가리키는 연결 없음


def test_new_links_are_drafts():
    """이번에 추가한 연결은 각각 검토 전(verified=FALSE)이어야 한다 (다른 연결 상태와 상관없이 직접 확인)."""
    added = {("정보처리기사", "CS217"), ("ADsP", "CS203"), ("ADsP", "CS212"), ("ADsP", "CS304")}
    rows = {(r["cert"], r["course_id"]): r for r in cur.cert_course_rows()}
    assert added <= set(rows)
    assert all(rows[k]["verified"].strip().upper() == "FALSE" for k in added)
