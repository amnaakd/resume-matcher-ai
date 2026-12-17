
import pytest

from src.matcher.taxonomy.normalizer import extract_skills


def test_python_extraction():
    result = extract_skills("I know Python")
    assert "python" in result["canonical_skills"]


def test_python_alias():
    result = extract_skills("I use Python3 and Py")
    assert "python" in result["canonical_skills"]


def test_nodejs_aliases():
    result = extract_skills("NodeJS and Node.js")
    assert "nodejs" in result["canonical_skills"]


def test_scikit_learn_aliases():
    result = extract_skills("I use sklearn")
    assert "scikit-learn" in result["canonical_skills"]


def test_cpp_punctuation():
    result = extract_skills("I know C++")
    assert "cpp" in result["canonical_skills"]


def test_csharp_punctuation():
    result = extract_skills("I know C#")
    assert "csharp" in result["canonical_skills"]


def test_dotnet_punctuation():
    result = extract_skills("I use .NET")
    assert "dotnet" in result["canonical_skills"]


def test_go_programming_language():
    result = extract_skills("I develop applications using Go")
    assert "go" in result["canonical_skills"]


def test_go_does_not_match_google():
    result = extract_skills("I use Google Sheets")
    assert "go" not in result["canonical_skills"]


def test_go_does_not_match_good():
    result = extract_skills("I have good teamwork skills")
    assert "go" not in result["canonical_skills"]


def test_r_does_not_match_react():
    result = extract_skills("I build applications using React")
    assert "r" not in result["canonical_skills"]


def test_duplicate_skills_are_unique():
    result = extract_skills("Python, Python3, py")
    assert result["canonical_skills"].count("python") == 1


def test_empty_text():
    result = extract_skills("")
    assert result["canonical_skills"] == []
    assert result["matched_aliases"] == []


def test_whitespace_text():
    result = extract_skills("   ")
    assert result["canonical_skills"] == []
    assert result["matched_aliases"] == []


def test_multiple_skills():
    result = extract_skills("Python, Docker, React, PostgreSQL")
    assert result["canonical_skills"] == [
        "docker",
        "postgresql",
        "python",
        "react"
    ]


def test_canonical_skills_are_sorted():
    result = extract_skills("React, Python, Docker")
    assert result["canonical_skills"] == sorted(
        result["canonical_skills"]
    )


def test_matched_aliases_preserve_original_text():
    result = extract_skills("I know Python3 and NodeJS")
    assert "Python3" in result["matched_aliases"]
    assert "NodeJS" in result["matched_aliases"]


def test_invalid_input():
    with pytest.raises(TypeError):
        extract_skills(None)

def test_c_does_not_match_inside_other_skills():
    result = extract_skills("I work with C++ and React")
    assert "c" not in result["canonical_skills"]
    assert "cpp" in result["canonical_skills"]


def test_r_does_not_match_inside_words():
    result = extract_skills("I use React for frontend development")
    assert "r" not in result["canonical_skills"]


def test_ai_does_not_match_inside_email():
    result = extract_skills("I have experience with email communication")
    assert "artificial-intelligence" not in result["canonical_skills"]


def test_node_js_does_not_match_javascript():
    result = extract_skills("I work with node js")

    assert "nodejs" in result["canonical_skills"]
    assert "javascript" not in result["canonical_skills"]