import pytest
from src.profiles.people import PeopleProfile, get_category, parse_coords


def _make_binding(
    uri="http://www.wikidata.org/entity/Q42",
    name="Douglas Adams",
    dob="1952-03-11T00:00:00Z",
    dod="2001-05-11T00:00:00Z",
    birth_place="Cambridge",
    birth_country="United Kingdom",
    death_place="Santa Barbara",
    death_country="United States",
    citizenship="United Kingdom",
    links="120",
    occupation=None,
    birth_coords=None,
    death_coords=None,
    name_pl=None,
):
    b = {
        "person": {"value": uri},
        "personLabel": {"value": name},
        "dob": {"value": dob},
        "dod": {"value": dod},
        "birthPlaceLabel": {"value": birth_place},
        "birthCountryLabel": {"value": birth_country},
        "deathPlaceLabel": {"value": death_place},
        "deathCountryLabel": {"value": death_country},
        "citizenshipLabel": {"value": citizenship},
        "links": {"value": links},
    }
    if occupation:
        b["occupationLabel"] = {"value": occupation}
    if birth_coords:
        b["birthCoords"] = {"value": birth_coords}
    if death_coords:
        b["deathCoords"] = {"value": death_coords}
    if name_pl:
        b["namePl"] = {"value": name_pl}
    return b


class TestParseOccupation:
    def test_single_occupation(self):
        bindings = [_make_binding(occupation="writer")]
        result = PeopleProfile().parse_results([bindings[0]])
        assert len(result) == 1
        assert result[0]["occupation"] == "writer"

    def test_multiple_occupations_from_multiple_bindings(self):
        bindings = [
            _make_binding(occupation="writer"),
            _make_binding(occupation="screenwriter"),
        ]
        result = PeopleProfile().parse_results(bindings)
        assert len(result) == 1
        assert "screenwriter" in result[0]["occupation"]
        assert "writer" in result[0]["occupation"]

    def test_no_occupation(self):
        bindings = [_make_binding()]
        result = PeopleProfile().parse_results([bindings[0]])
        assert len(result) == 1
        assert result[0]["occupation"] is None
        assert result[0]["category"] == "Other"

    def test_category_is_set(self):
        bindings = [_make_binding(occupation="physicist")]
        result = PeopleProfile().parse_results([bindings[0]])
        assert result[0]["category"] == "Science & Math"

    def test_uri_field_present(self):
        bindings = [_make_binding()]
        result = PeopleProfile().parse_results([bindings[0]])
        assert "uri" in result[0]
        assert result[0]["uri"] == "http://www.wikidata.org/entity/Q42"


@pytest.mark.parametrize(
    "occupations, expected_category",
    [
        (["politician"], "Politics & Law"),
        (["physicist"], "Science & Math"),
        (["writer"], "Arts & Literature"),
        (["singer"], "Music"),
        (["actor"], "Film & Theater"),
        (["boxer"], "Sports"),
        (["philosopher"], "Religion & Philosophy"),
        (["admiral"], "Military"),
        (["economist"], "Business & Economics"),
        (["physician"], "Medicine"),
        (["explorer"], "Exploration & Travel"),
        (["unknown_thing"], "Other"),
        ([], "Other"),
    ],
)
def test_get_category(occupations, expected_category):
    assert get_category(occupations) == expected_category


def test_get_category_first_match_wins():
    assert get_category(["zoologist", "politician"]) == "Science & Math"


def test_get_category_case_insensitive():
    assert get_category(["Physicist"]) == "Science & Math"
    assert get_category(["POLITICIAN"]) == "Politics & Law"


class TestParseCoords:
    @pytest.mark.parametrize(
        "wkt, expected",
        [
            ("Point(13.3815 52.5125)", (52.5125, 13.3815)),
            ("Point(-73.9857 40.7484)", (40.7484, -73.9857)),
            ("Point(0.0 0.0)", (0.0, 0.0)),
            (None, (None, None)),
            ("", (None, None)),
            ("garbage", (None, None)),
        ],
    )
    def test_parse_coords(self, wkt, expected):
        assert parse_coords(wkt) == expected


class TestParseCoordinatesAndPolish:
    def test_coordinates_extracted(self):
        bindings = [_make_binding(
            birth_coords="Point(0.1218 52.2053)",
            death_coords="Point(-119.6982 34.4208)",
        )]
        result = PeopleProfile().parse_results(bindings)
        assert result[0]["birth_lat"] == pytest.approx(52.2053)
        assert result[0]["birth_lon"] == pytest.approx(0.1218)
        assert result[0]["death_lat"] == pytest.approx(34.4208)
        assert result[0]["death_lon"] == pytest.approx(-119.6982)

    def test_no_coordinates(self):
        bindings = [_make_binding()]
        result = PeopleProfile().parse_results([bindings[0]])
        assert result[0]["birth_lat"] is None
        assert result[0]["death_lon"] is None

    def test_polish_name(self):
        bindings = [_make_binding(name_pl="Jan III Sobieski")]
        result = PeopleProfile().parse_results([bindings[0]])
        assert result[0]["name_pl"] == "Jan III Sobieski"

    def test_no_polish_name(self):
        bindings = [_make_binding()]
        result = PeopleProfile().parse_results([bindings[0]])
        assert result[0]["name_pl"] is None
