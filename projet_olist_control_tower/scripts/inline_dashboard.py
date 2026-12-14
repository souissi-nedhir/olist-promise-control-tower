"""Assemble le tableau de bord autonome : template + données JSON intégrées.
Usage : python3 -I inline_dashboard.py <template.html> <data.json> <sortie.html>"""
import sys
t = open(sys.argv[1], encoding="utf-8").read()
d = open(sys.argv[2], encoding="utf-8").read().replace("</", "<\\/")
open(sys.argv[3], "w", encoding="utf-8").write(t.replace("/*__DATA__*/", d))
