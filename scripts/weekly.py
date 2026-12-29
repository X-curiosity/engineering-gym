"""Build one seven-question set from the latest published observations."""
import csv
import io
import json
import math
import os

import time
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import URLError

ROOT = Path(__file__).resolve().parents[1] / 'site'
ARCHIVE = ROOT / 'weeks.json'
NOAA = 'https://services.swpc.noaa.gov/text/daily-solar-indices.txt'
INDEX = 'https://earthquake.usgs.gov/earthquakes/feed/v1.0/csv.php'
FEED = '/earthquakes/feed/v1.0/summary/4.5_week.csv'
USGS = 'https://earthquake.usgs.gov' + FEED
SOURCES = [['NOAA', NOAA], ['USGS', INDEX]]


class DirectOnly(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Links(HTMLParser):
    found = False

    def handle_starttag(self, tag, attrs):
        if tag == 'a' and dict(attrs).get('href') == FEED:
            self.found = True


def get(url):
    if url not in (NOAA, INDEX, USGS):
        raise ValueError('Unknown feed')
    for attempt in range(3):
        try:
            request = Request(url, headers={'User-Agent': 'EngineeringGym/1.0 (+https://github.com/X-curiosity/engineering-gym)'})
            with build_opener(DirectOnly).open(request, timeout=20) as response:
                data = response.read(2_000_001)
            if len(data) > 2_000_000:
                raise ValueError('Unexpected feed size')
            return data.decode('utf-8')
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def observations(today):
    links = Links()
    links.feed(get(INDEX))
    if not links.found:
        raise ValueError('USGS weekly feed link missing')
    quakes = []
    for row in csv.DictReader(io.StringIO(get(USGS))):
        when = date.fromisoformat(row['time'][:10])
        mag = float(row['mag'])
        if row['type'] == 'earthquake' and 4.5 <= mag <= 10 and 0 <= (today - when).days <= 7:
            quakes.append(mag)
    flux = {}
    for line in get(NOAA).splitlines():
        f = line.split()
        if len(f) >= 5 and f[0].isdigit():
            day = date(*map(int, f[:3]))
            value = int(f[3])
            if 0 < (today-day).days <= 12 and 40 <= value <= 1000:
                flux[day] = value
    if len(flux) < 7 or len(quakes) < 5:
        raise ValueError('Insufficient recent data')
    return [flux[d] for d in sorted(flux)[-7:]], sorted(quakes, reverse=True)


def build(today, flux, mags):
    week = today - timedelta(days=today.weekday())
    n = len(mags)
    peak = max(mags)
    variant = (week.toordinal() // 7) % 3
    label = week.strftime('%d %b %Y')
    day = today.isoformat()
    solar = f'On {day}, the latest seven available daily NOAA radio flux values were {", ".join(map(str, flux))} sfu. '
    seismic = f'The USGS weekly M4.5+ feed on {day} contained {n} earthquakes. '
    rows = []

    def add(title, topic, level, question, answer, unit, hint, formula, steps, concept, article, source):
        rows.append([title+' · '+label, topic, level, question, round(answer, 9), unit, hint,
                     formula, steps, concept, article, SOURCES[source]])

    mean = sum(flux)/7
    if variant == 0:
        add('Solar Baseline', 1, 0, solar+'What is their arithmetic mean?', mean, 'sfu',
            'Each day has the same weight.', 'μ = Σx / n', f'The seven values sum to {sum(flux)}.|Divide by 7.',
            'Arithmetic mean', 'Arithmetic_mean', 0)
    else:
        sd = math.sqrt(sum((v-mean)**2 for v in flux)/(7 if variant == 1 else 6))
        pop = 'population' if variant == 1 else 'sample'
        add('Solar Variability', 1, 1, solar+f'Find the {pop} standard deviation.', sd, 'sfu',
            'First calculate the average.', 'σ = √(Σ(x − μ)² / '+('7' if variant==1 else '6')+')',
            f'The mean is {mean:.5f} sfu.|Sum the squared deviations from that mean, divide by {7 if variant==1 else 6} and take the square root.',
            'Standard deviation', 'Standard_deviation', 0)

    samples = [100, 200, 250][variant]
    duration = [15, 30, 45][variant]
    size = n*samples*duration*3*2
    add('Seismic Buffer', 2, 1, seismic+f'A recorder keeps {duration} seconds per event at {samples} samples/s on each of three axes. Each sample uses 16 bits per axis. How many bytes are needed without headers?',
        size, 'bytes', 'Convert each 16-bit value into two bytes.', 'bytes = events × seconds × rate × axes × bytes per value',
        f'Each event has {duration*samples*3} values.|Multiply by 2 bytes and then by {n} events.', 'Sampling', 'Sampling_(signal_processing)', 1)

    watts = [12, 18, 25][variant]
    minutes = [4, 8, 12][variant]
    add('Station Energy', 0, 0, seismic+f'A network spends {minutes} minutes processing each event at {watts} W. How much energy does processing use in total?',
        n*watts*minutes/60, 'Wh', 'Convert minutes to hours.', 'E = P × t',
        f'Total processing takes {n*minutes} minutes.|Divide by 60 and multiply by {watts} W.', 'Watt-hour', 'Kilowatt-hour', 1)

    choices = [n, n+1, n*3][variant]
    task = ['one ID per event','one ID per event plus a reserved code','one ID per event per axis for three axes'][variant]
    add('Event Addresses', 4, 0, seismic+f'You need {task}. How many bits must each fixed-width binary ID have at minimum?',
        math.ceil(math.log2(choices)), 'bits required', 'Count how many distinct codes are needed.', 'b = ⌈log₂ N⌉',
        f'There are {choices} codes to represent.|Take the base-2 logarithm and round up.', 'Binary logarithm', 'Binary_logarithm', 1)

    half = [6, 12, 18][variant]
    delay = [5, 7, 9][variant]
    add('Calibration Clock', 3, 2, seismic+f'A lab replays each event in {delay} minutes, sequentially with no gaps. Its calibration source has a half-life of {half} hours. What percentage of the initial activity remains at the end?',
        100*2**(-n*delay/(60*half)), '%', 'Express the replay time in half-lives.', 'A% = 100 × 2^(−t/T½)',
        f'The replay takes {n*delay} minutes. One half-life is {half*60} minutes.|Divide the duration by that half-life and use its negative as the exponent of 2. Multiply by 100.',
        'Half-life', 'Half-life', 1)

    delta = [4.5, 4, 3.5][variant]
    add('Seismic Energy Ratio', 0, 1, f'The largest earthquake magnitude in the USGS weekly feed on {day} was {peak:g}. Model radiated energy as proportional to 10^(1.5 M). How many times as much energy does this event radiate as a magnitude {delta:g} event?',
        10**(1.5*(peak-delta)), '×', 'The proportionality constant cancels.', 'E₁ / E₂ = 10^(1.5 × (M₁ − M₂))',
        f'The magnitude difference is {peak-delta:.2f}.|Multiply this difference by 1.5 and raise 10 to that power.',
        'Magnitude and energy', 'https://www.usgs.gov/programs/earthquake-hazards/earthquake-magnitude-energy-release-and-shaking-intensity', 1)

    error = [.01, .05, .1][variant]
    p = sum(x>mean for x in flux)/7
    q = p*(1-error)+(1-p)*error

    def entropy(x):
        return -x*math.log2(x)-(1-x)*math.log2(1-x)
    add('Solar Telemetry', 4, 3, solar+f'Choose a day uniformly. A transmitter sends a one if flux strictly exceeds the mean, otherwise zero. The bit independently flips with probability {error}. Find the mutual information between input and output.',
        entropy(q)-entropy(error), 'bits', 'Calculate the probability of receiving a one, including flips in both directions.',
        'I = H₂(p(1−e)+(1−p)e) − H₂(e),  H₂(x) = −x log₂ x − (1−x) log₂(1−x)',
        f'The mean is {mean:.5f} sfu. The fraction above it is {p:.6f}.|After flips, the probability of a one is {q:.6f}.|Subtract the binary entropy of {error} from the output entropy.',
        'Mutual information', 'Mutual_information', 0)
    return rows


def validate(rows):
    if len(rows) != 7 or {r[1] for r in rows} != set(range(5)) or len({r[0] for r in rows}) != 7:
        raise ValueError('Incomplete set')
    for r in rows:
        if len(r) != 12 or r[2] not in range(4) or not math.isfinite(r[4]) or r[4] < 0 or r[-1] not in SOURCES:
            raise ValueError('Invalid puzzle')
        if not all(isinstance(r[i],str) and 0<len(r[i])<=800 for i in (0,3,5,6,7,8,9,10)):
            raise ValueError('Invalid text')


def run(today):
    key = str(today - timedelta(days=today.weekday()))
    archive = json.loads(ARCHIVE.read_text()) if ARCHIVE.exists() else {}
    if key in archive:
        validate(archive[key])
        print('Set already published for', key)
        return
    rows = build(today, *observations(today))
    validate(rows)
    archive[key] = rows
    temp = ARCHIVE.with_suffix('.tmp')
    temp.write_text(json.dumps(archive, indent=2, ensure_ascii=False)+'\n')
    os.replace(temp, ARCHIVE)
    print('Added seven puzzles for', key)


if __name__ == '__main__':
    run(datetime.now(timezone.utc).date())
