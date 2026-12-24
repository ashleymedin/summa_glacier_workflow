"""Prints every search of every glacier and Slate case, to compare calibrate.py before and after an edit: check_search.py > file"""
import os, sys
sys.path.insert(0, os.path.join(os.path.abspath(__file__).rsplit("/scratch/", 1)[0], "runs"))
import calibrate as c
for case in ("wolverine_added_10b", "wolverine_general", "wolverine_delta_trib", "wolverine_general_trib", "gulkana_added_10b", "gulkana_general", "gulkana_stream",
             "gulkana_general_stream", "lemon_grus_snow", "lemon_general_grus", "lemon_stream_trib", "lemon_general_trib", "slate_added", "slate_general", "slate_added_stream", "slate_general_stream"):
    for name in sys.argv[1:] or ("domain", "domain_soil", "stream"):
        print(case, name, sorted(c.search_for(case, name).items(), key=lambda kv: kv[0]))
