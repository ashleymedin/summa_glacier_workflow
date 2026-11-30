#!/usr/bin/env python3
"""Move SUMMA input files to the gwTemp decision (SUMMA branch gw-temp): deepTherml keeps none and bedrockLyrs, and the
groundwater temperature that was deepTherml aquiferTemp or airTempGW becomes gwTemp aquiferTemp or airTemp; every
modelDecisions.txt gets a gwTemp line (soilBase where it had none) and the option notes, and the basinParamInfo.txt note on
C_ATGW names gwTemp. Files are edited in place; prints each one changed.

    ./migrate_decisions.py ROOT [ROOT ...]
"""
import os
import re
import sys

GW = {"aquiferTemp": "aquiferTemp", "airTempGW": "airTemp"}
NOTE_OLD = re.compile(r"! \(33\) choice of deep thermal state below soil, setting groundwater temperature to the channel\n"
                      r"(?:! (?:none|aquiferTemp|airTempGW|bedrockLyrs) .*\n)+")
NOTE_33 = ("! (33) choice of deep thermal state below the soil column\n"
           "! none        ! the soil column ends at the base of its hydrologically active layers\n"
           "! bedrockLyrs ! the deepest soil layers carry heat alone, extending the column into bedrock\n")
NOTE_35 = ("! -----------------------------------------------------------------------------------------------\n"
           "! (35) temperature of the groundwater reaching the channel\n"
           "! soilBase    ! the deepest soil layer that carries water, floored at freezing (default)\n"
           "! aquiferTemp ! a well-mixed temperature carried by the aquifer, recharged at the soil-base temperature\n"
           "! airTemp     ! groundwater temperature scaled from the air temperature, Wade et al. (2024)\n")


def decisions(path):
    text = open(path).read()
    if not re.search(r"(?m)^!?(deepTherml|hyporhTdyn)\s", text):
        return False
    new = text
    m = re.search(r"(?m)^(!?)deepTherml(\s+)(\S+)(.*)$", new)
    gw = "soilBase"
    if m and m.group(3) in GW:
        gw = GW[m.group(3)]
        new = new[:m.start()] + f"{m.group(1)}deepTherml{m.group(2)}{'none'.ljust(len(m.group(3)))}{m.group(4)}" + new[m.end():]
    if not re.search(r"(?m)^!?gwTemp\s", new):
        anchor = re.search(r"(?m)^(!?)hyporhTdyn\s.*\n", new) or re.search(r"(?m)^(!?)deepTherml\s.*\n", new)
        line = f"{anchor.group(1)}gwTemp                          {gw:<15} ! (35) temperature of the groundwater reaching the channel\n"
        if anchor.group(1):  # a commented block keeps its columns one character in
            line = f"!gwTemp                          {gw:<15} ! (35) temperature of the groundwater reaching the channel\n"
        new = new[:anchor.end()] + line + new[anchor.end():]
    new = NOTE_OLD.sub(NOTE_33, new)
    if "! soilBase    !" not in new:
        hyp = re.search(r"! \(34\) hyporheic exchange in a stream domain\n(?:! (?![-*]).*\n)+", new)
        if hyp:
            new = new[:hyp.end()] + NOTE_35 + new[hyp.end():]
    if new != text:
        open(path, "w").write(new)
        return True
    return False


def basin_params(path):
    text = open(path).read()
    new = text.replace("! groundwater temperature (deepTherml = airTempGW)", "! groundwater temperature (gwTemp = airTemp)")
    if new != text:
        open(path, "w").write(new)
        return True
    return False


for root in sys.argv[1:]:
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in (".git", "build", "external", "__pycache__")]
        for f in files:
            p = os.path.join(d, f)
            if os.path.islink(p):
                continue
            if f.endswith(".txt") and "ecision" in f and decisions(p):
                print("decisions", p)
            elif f == "basinParamInfo.txt" and basin_params(p):
                print("basin params", p)
