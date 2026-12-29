"""Stream Google Books 1-grams (version 20200217, American English) and keep dictionary words.

No cipher is read here. Counts are summed over 1950-1969, case folded, POS-tagged forms skipped.
Usage: python3 code/build_unigrams.py DICTIONARY.txt OUT.csv
"""
import csv
import gzip
import hashlib
import json
import sys
import urllib.request
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

BASE = "https://storage.googleapis.com/books/ngrams/books/20200217/eng-us/1-%05d-of-00014.gz"
FIRST, LAST = 1950, 1969


class Hashing:
    """File-like wrapper that hashes and counts the compressed bytes as they are read."""

    def __init__(self, raw):
        self.raw, self.sha, self.size = raw, hashlib.sha256(), 0

    def read(self, n=-1):
        data = self.raw.read(n)
        self.sha.update(data)
        self.size += len(data)
        return data


def shard(job):
    index, words = job
    for attempt in range(4):
        try:
            return index, *read_shard(index, words)
        except Exception as err:  # network cut: restart the shard from scratch
            print("retry shard", index, repr(err), flush=True)
    raise RuntimeError("shard %d failed" % index)


def read_shard(index, words):
    counts = Counter()
    with urllib.request.urlopen(BASE % index, timeout=120) as raw:
        expected = int(raw.headers["Content-Length"])
        src = Hashing(raw)
        with gzip.open(src, "rb") as fh:
            for line in fh:
                head, _, rest = line.partition(b"\t")
                if not head.isalpha():
                    continue
                word = head.decode("utf-8").upper()
                if word not in words:
                    continue
                for cell in rest.split(b"\t"):
                    year, match, _ = cell.split(b",")
                    if FIRST <= int(year) <= LAST:
                        counts[word] += int(match)
        if src.size != expected:
            raise IOError("short read")
    print("shard", index, "done", len(counts), flush=True)
    return counts, src.sha.hexdigest(), src.size


def main():
    words = frozenset(open(sys.argv[1], encoding="ascii").read().split())
    total, sources = Counter(), []
    with ProcessPoolExecutor(4) as pool:
        for index, counts, sha, size in pool.map(shard, [(i, words) for i in range(14)]):
            total.update(counts)
            sources.append({"url": BASE % index, "sha256": sha, "bytes": size})
    with open(sys.argv[2], "w", newline="", encoding="ascii") as fh:
        out = csv.writer(fh, lineterminator="\n")
        out.writerow(["word", "count_1950_1969"])
        out.writerows((w, total[w]) for w in sorted(words))
    with open(sys.argv[2] + ".sources.json", "w", encoding="ascii") as fh:
        json.dump(sources, fh, indent=1)
    print("words", len(words), "never seen", sum(1 for w in words if not total[w]))


if __name__ == "__main__":
    main()
