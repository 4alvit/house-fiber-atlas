#!/usr/bin/env python3
"""Print independently fictional numerical examples; never writes site output."""
import json
from pathlib import Path

from numerical.dc import operating_point
from numerical.hydronics import collector, section_head


def main():
    fixture = json.loads((Path(__file__).resolve().parents[1] /
                          "examples/numerical-demo.json").read_text())
    if fixture.get("schema") != "atlas.numerical-example.v1" or fixture.get("synthetic") is not True:
        raise ValueError("Expected the independently fictional numerical fixture")
    print(json.dumps({"synthetic": True,
                      "dc": operating_point(**fixture["dc"]),
                      "collector": collector(**fixture["collector"]),
                      "pipe": section_head(**fixture["pipe"])}, indent=2))


if __name__ == "__main__":
    main()
