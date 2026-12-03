"""Docker inspection compatibility must use the explicit test network."""

from ipaddress import IPv4Address

import pytest

from tests.integration.test_sip_wire import container_ipv4


@pytest.mark.parametrize("legacy", [False, True])
def test_docker_network_address_is_version_independent(legacy):
    settings = {"Networks": {"bridge": {"IPAddress": "172.18.0.9"}}}
    if legacy:
        settings["IPAddress"] = "172.18.0.9"
    assert container_ipv4({"NetworkSettings": settings}) == "172.18.0.9"


def test_network_selection_is_explicit():
    container = {
        "NetworkSettings": {
            "IPAddress": "172.18.0.9",
            "Networks": {
                "bridge": {"IPAddress": "172.18.0.9"},
                "lab": {"IPAddress": "172.19.0.5"},
            },
        }
    }
    assert container_ipv4(container, "lab") == "172.19.0.5"


@pytest.mark.parametrize("address", ["", "invalid", "::1", str(IPv4Address(0)), "127.0.0.1"])
def test_unusable_network_address_rejected(address):
    with pytest.raises(ValueError):
        container_ipv4({"NetworkSettings": {"Networks": {"bridge": {"IPAddress": address}}}})


def test_missing_network_is_not_guessed():
    with pytest.raises(ValueError):
        container_ipv4({"NetworkSettings": {"IPAddress": "172.18.0.9", "Networks": {}}})
