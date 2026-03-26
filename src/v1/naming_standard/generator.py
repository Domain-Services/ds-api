import secrets
import string

from src.v1.naming_standard.dictioneries import (
    environments,
    islands,
    locations,
    networks,
    spaces,
)

from .utils import zone_exists


def generate_computer_name(project, role, number, region, environment, island, network):
    hostname, domain = (
        f"{project}-{locations[region]["host"]}{
        environments[environment]["host"]}{islands[island]["host"]}-{role}{number}",
        networks[network]["host"],
    )

    return hostname, domain


def generate_dns_record_name(
    project, role, number, region, environment, island, network, space
):
    recordSuffix = f"{islands[island]["cname"]}.{networks[network]["cname"]}.{locations[region]["cname"]}.{spaces[space]}"[
        1:
    ]

    zoneSubDomains = recordSuffix.split(".")
    nonZoneSubDomains: list[str] = []
    for _ in zoneSubDomains:
        curZone = ".".join(zoneSubDomains)
        if zone_exists(zone=curZone):
            break
        else:
            nonZoneSubDomains.append(zoneSubDomains.pop(0))

    subDomain = ".".join(nonZoneSubDomains)
    recordName = f"{project}-{environments[environment]["cname"]}-{role}-{number}.{subDomain}".rstrip(
        "."
    )
    recordZone = ".".join(zoneSubDomains)

    return recordName, recordZone


def generateGMSAName(project, role, region, environment, island, network):
    hostname, domain = (
        f"g_{project}_{locations[region]["host"]}{
        environments[environment]["host"]}{islands[island]["host"]}_{role}",
        networks[network]["host"],
    )

    return hostname, domain
