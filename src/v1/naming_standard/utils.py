import dns.resolver


def zone_exists(zone: str):
    try:
        dns.resolver.resolve(zone, "SOA")
        return True
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
        return False
    except Exception as e:
        print(f"An error occurred: {e}")
        return False