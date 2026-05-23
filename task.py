
import timeit
import os
from statistics import mean


def kmp_search(text: str, pattern: str) -> int:
	if pattern == "":
		return 0
	m = len(pattern)
	lps = [0] * m
	length = 0
	i = 1
	while i < m:
		if pattern[i] == pattern[length]:
			length += 1
			lps[i] = length
			i += 1
		else:
			if length != 0:
				length = lps[length - 1]
			else:
				lps[i] = 0
				i += 1

	n = len(text)
	i = j = 0
	while i < n:
		if pattern[j] == text[i]:
			i += 1
			j += 1
			if j == m:
				return i - j
		else:
			if j != 0:
				j = lps[j - 1]
			else:
				i += 1
	return -1


def rabin_karp_search(text: str, pattern: str) -> int:
	if pattern == "":
		return 0
	n = len(text)
	m = len(pattern)
	if m > n:
		return -1
	base = 256
	mod = 10**9 + 7
	hpat = 0
	htext = 0
	power = 1
	for i in range(m - 1):
		power = (power * base) % mod
	for i in range(m):
		hpat = (hpat * base + ord(pattern[i])) % mod
		htext = (htext * base + ord(text[i])) % mod
	for s in range(n - m + 1):
		if hpat == htext:
			if text[s:s + m] == pattern:
				return s
		if s < n - m:
			htext = (htext - ord(text[s]) * power) % mod
			htext = (htext * base + ord(text[s + m])) % mod
			htext = (htext + mod) % mod
	return -1


def boyer_moore_search(text: str, pattern: str) -> int:
	if pattern == "":
		return 0
	n = len(text)
	m = len(pattern)
	if m > n:
		return -1
	last = {}
	for i, ch in enumerate(pattern):
		last[ch] = i
	s = 0
	while s <= n - m:
		j = m - 1
		while j >= 0 and pattern[j] == text[s + j]:
			j -= 1
		if j < 0:
			return s
		bc_index = last.get(text[s + j], -1)
		shift = j - bc_index
		if shift < 1:
			shift = 1
		s += shift
	return -1


ALGORITHMS = {
	'KMP': kmp_search,
	'Rabin-Karp': rabin_karp_search,
	'Boyer-Moore': boyer_moore_search,
}


def choose_patterns(text: str):
	cleaned = text.replace('\n', ' ')
	cleaned = ' '.join(cleaned.split())
	if len(cleaned) == 0:
		return "", "NO_SUCH_PATTERN_12345"
	start = 0 if len(cleaned) < 200 else 50
	existing = cleaned[start:start + 30]
	existing = existing.strip()
	if existing == "":
		existing = cleaned[:10]
	not_exist = existing + "_DOES_NOT_EXIST_999"
	return existing, not_exist


def benchmark(text: str, pattern: str, runs: int = 50):
	results = {}
	for name, func in ALGORITHMS.items():
		timer = timeit.Timer(lambda f=func, t=text, p=pattern: f(t, p))
		total = timer.timeit(number=runs)
		results[name] = total / runs
	return results


def run_all(files):
	summary = {}
	for path in files:
		if not os.path.exists(path):
			print(f"File not found: {path}")
			continue
		with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
			text = fh.read()
		existing, not_exist = choose_patterns(text)
		# choose runs based on text length
		runs = 50
		if len(text) < 2000:
			runs = 500
		elif len(text) > 200000:
			runs = 5
		res_exist = benchmark(text, existing, runs=runs)
		res_not = benchmark(text, not_exist, runs=runs)
		summary[path] = {
			'pattern_existing': existing,
			'pattern_not_existing': not_exist,
			'runs': runs,
			'times_existing': res_exist,
			'times_not_existing': res_not,
		}
	return summary


def format_report(summary):
	lines = []
	lines.append('Порівняння алгоритмів пошуку підрядка')
	for path, data in summary.items():
		lines.append(f"\nФайл: {os.path.basename(path)}\n")
		lines.append(f"- Кількість прогонів: {data['runs']}")
		lines.append(f"- Патерн (існуючий): `{data['pattern_existing']}`")
		lines.append(f"- Патерн (вигаданий): `{data['pattern_not_existing']}`\n")
		lines.append('Час (усереднено, секунди) при знаходженому патерні:')
		for name, t in data['times_existing'].items():
			lines.append(f"- **{name}**: {t:.6f}")
		lines.append('\n')
		lines.append('Час (усереднено, секунди) при невідомому патерні:')
		for name, t in data['times_not_existing'].items():
			lines.append(f"- **{name}**: {t:.6f}")
		lines.append('\n')

	return '\n'.join(lines)


if __name__ == '__main__':
	files = ['article1.txt', 'article2.txt']
	summary = run_all(files)
	report = format_report(summary)
	print(report)
	print('Benchmark finished.')
