"""Insert a summary block after the header of a transcript produced by transcript_md.py."""
import sys
transcript, summary, out = sys.argv[1], sys.argv[2], sys.argv[3]
t = open(transcript, encoding='utf-8').read()
s = open(summary, encoding='utf-8').read()
head, sep, rest = t.partition('---\n')   # header ends at the first horizontal rule
open(out, 'w', encoding='utf-8').write(head + sep + '\n' + s + rest)
print('wrote', out)
