import json
import sys
import unittest

import waechter

HEADER = "IP address       HW type     Flags       HW address            Mask     Device\n"
ROUTER, LAPTOP, EVIL = "aa:aa:aa:aa:aa:01", "aa:aa:aa:aa:aa:02", "aa:aa:aa:aa:aa:66"


def table(*rows):
    return waechter.parse_arp(HEADER + "".join(f"{ip} 0x1 {flags} {mac} * wlan0\n" for ip, flags, mac in rows))


class Parsing(unittest.TestCase):
    def test_incomplete_entries_are_ignored(self):
        parsed = table(("10.0.0.1", "0x2", ROUTER), ("10.0.0.9", "0x0", "00:00:00:00:00:00"))
        self.assertEqual(parsed, {("wlan0", "10.0.0.1"): ROUTER})

    def test_finds_the_router(self):
        routes = ("Iface Destination Gateway Flags RefCnt Use Metric Mask MTU Window IRTT\n"
                  "wlan0 00000000 0100000A 0003 0 0 600 00000000 0 0 0\n"
                  "wlan0 0000000A 00000000 0001 0 0 600 00FFFFFF 0 0 0\n")
        self.assertEqual(waechter.parse_gateways(routes), {("wlan0", "10.0.0.1")})


class Windows(unittest.TestCase):
    def test_powershell_output_is_understood(self):
        text = json.dumps({
            "neighbors": [
                {"InterfaceAlias": "WLAN", "IPAddress": "10.0.0.1", "LinkLayerAddress": "AA-AA-AA-AA-AA-01"},
                {"InterfaceAlias": "WLAN", "IPAddress": "10.0.0.9", "LinkLayerAddress": "00-00-00-00-00-00"},
                {"InterfaceAlias": "WLAN", "IPAddress": "10.0.0.8", "LinkLayerAddress": ""},
                {"InterfaceAlias": "WLAN", "IPAddress": "10.0.0.255", "LinkLayerAddress": "FF-FF-FF-FF-FF-FF"},
                {"InterfaceAlias": "WLAN", "IPAddress": "224.0.0.22", "LinkLayerAddress": "01-00-5E-00-00-16"},
            ],
            "routes": [{"InterfaceAlias": "WLAN", "NextHop": "10.0.0.1"}, {"InterfaceAlias": "VPN", "NextHop": "0.0.0.0"}],
        })
        self.assertEqual(waechter.parse_windows(text), ({("WLAN", "10.0.0.1"): ROUTER}, {("WLAN", "10.0.0.1")}))

    @unittest.skipUnless(sys.platform == "win32", "braucht Windows")
    def test_real_windows_table_can_be_read(self):
        table, gateways = waechter.read_windows()
        self.assertTrue(table)
        self.assertTrue(gateways)


class Alerts(unittest.TestCase):
    gateways = {("wlan0", "10.0.0.1")}

    def test_quiet_network_gives_no_alert(self):
        now = table(("10.0.0.1", "0x2", ROUTER), ("10.0.0.5", "0x2", LAPTOP))
        self.assertEqual(waechter.find_alerts(dict(now), now, self.gateways), [])

    def test_new_device_gives_no_alert(self):
        old = table(("10.0.0.1", "0x2", ROUTER))
        now = table(("10.0.0.1", "0x2", ROUTER), ("10.0.0.5", "0x2", LAPTOP))
        self.assertEqual(waechter.find_alerts(old, now, self.gateways), [])

    def test_changed_router_address_is_an_alert(self):
        old = table(("10.0.0.1", "0x2", ROUTER))
        now = table(("10.0.0.1", "0x2", EVIL))
        alerts = waechter.find_alerts(old, now, self.gateways)
        self.assertEqual(len(alerts), 1)
        self.assertIn("Router", alerts[0])

    def test_attack_that_was_already_running_is_found(self):
        now = table(("10.0.0.1", "0x2", EVIL), ("10.0.0.66", "0x2", EVIL))
        alerts = waechter.find_alerts({}, now, self.gateways)
        self.assertEqual(len(alerts), 1)
        self.assertIn("10.0.0.66", alerts[0])

    def test_shared_address_without_router_is_fine(self):
        now = table(("10.0.0.5", "0x2", LAPTOP), ("10.0.0.6", "0x2", LAPTOP))
        self.assertEqual(waechter.find_alerts({}, now, self.gateways), [])


if __name__ == "__main__":
    unittest.main()
