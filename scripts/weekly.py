"""Build a weekly set from course exercises and live observations."""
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

import harvest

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


def base_set(today, flux, mags):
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

    def entropy(x):
        return -x*math.log2(x)-(1-x)*math.log2(1-x)

    if variant == 1:
        frame = n * 6 + 12
        add('Radio Airtime', 2, 1, seismic+'A logger sends a single frame with a 12-byte header and 6 bytes per event. UART uses 8 data bits, one start bit, no parity and one stop bit. At 9600 bits/s, how long does transmission take?',
            frame*10/9.6, 'ms', 'Each byte takes 10 bit periods.', 't = 10 × bytes / baud',
            f'The frame contains {frame} bytes.|Multiply by 10 bits and divide by 9.6 bits per millisecond.',
            'UART framing', 'Universal_asynchronous_receiver-transmitter', 1)
        add('Backup Battery', 0, 1, seismic+'A receiver uses 15 Wh on standby each week plus 0.3 Wh per event. Its 12 V battery can discharge to 20% remaining. Assuming no conversion loss, what minimum battery capacity is needed for a week?',
            (15+.3*n)/9.6, 'Ah', 'Only 80% of the battery energy is usable.', 'Q = E / (0.8 V)',
            f'The total load uses {15+.3*n:.2f} Wh.|Divide by the usable fraction and then by 12 volts.',
            'Watt-hour', 'Kilowatt-hour', 1)
        add('Packet Loss', 4, 2, seismic+'A gateway sends one packet per event. Each is lost independently with probability 0.005. What is the probability, in percent, that at least one packet is lost?',
            100*(1-.995**n), '%', 'Find the chance all packets survive.', 'P = 1 − (1 − p)ⁿ',
            f'All {n} packets survive with probability 0.995^{n}.|Subtract from one and convert to percent.',
            'Bit error rate', 'Bit_error_rate', 1)
        add('Pulse Recovery', 3, 2, solar+f'A simulator maps each sfu of the maximum reading ({max(flux)} sfu) to 50 registered counts per second on a non-paralyzable counter with 10 μs dead time. Estimate the true Poisson arrival rate.',
            50*max(flux)/(1-.0005*max(flux)), 'counts/s', 'Only the live fraction records arrivals.', 'r = m / (1 − mτ)',
            f'The measured rate m is {50*max(flux)} per second.|Divide by 1 − m × 0.00001 to correct for dead time.',
            'Detector dead time', 'Dead_time', 0)
        add('Average Station Load', 0, 0, seismic+'Each event triggers a computation that consumes 75 joules. Find the average power in milliwatts over exactly seven days.',
            n*75000/604800, 'mW', 'Divide total energy by the number of seconds in a week.', 'P = E / t',
            f'The energy is {n*75} joules.|Divide by 604,800 seconds and multiply by 1,000.',
            'Watt-hour', 'Kilowatt-hour', 1)
        p = sum(x>mean for x in flux)/7
        add('Missed Solar Alerts', 4, 3, solar+'A random day is high if flux exceeds the mean. A detector alerts on 95% of high days and 4% of other days. What is the probability in percent that a day was high given no alert?',
            100*.05*p/(.05*p+.96*(1-p)), '%', 'Condition on a negative test and count missed high days.', 'P(H | quiet) = 0.05p / (0.05p + 0.96(1−p))',
            f'At a mean of {mean:.5f}, the high fraction p is {p:.6f}.|The missed high fraction is 0.05p. Divide by the full quiet fraction, then convert to percent.',
            'Bayes’ theorem', 'Bayes%27_theorem', 0)
        return rows

    if variant == 2:
        add('Flash Allocation', 2, 1, seismic+'Each event occupies 75 bytes. Records cannot cross 256-byte flash page boundaries. How many bytes of flash must be allocated in whole pages?',
            math.ceil(n/3)*256, 'bytes', 'First find the number of full records per page.', 'bytes = 256 × ⌈n / ⌊256/75⌋⌉',
            f'Each page holds three complete records.|Round {n}/3 up and multiply by 256 bytes.',
            'Binary storage units', 'Binary_logarithm', 1)
        add('Charging Window', 0, 1, seismic+'Each recording consumes 0.8 Wh. A 24 W panel charges the battery at 75% efficiency. How many minutes at rated power replace the recording energy?',
            n*.8/18*60, 'min', 'Use the panel’s effective charging power.', 't = E / (η P)',
            f'The panel delivers 18 W and the energy deficit is {n*.8:.2f} Wh.|Divide by 18 and convert hours to minutes.',
            'Photovoltaic systems', 'Photovoltaic_system', 1)
        add('Channel Bandwidth', 4, 2, seismic+'A link must carry 640 bits per event in a total transmission window of two seconds. For a Gaussian channel at 15 dB SNR, what is the minimum theoretical bandwidth?',
            n*320/math.log2(1+10**1.5), 'Hz', 'Solve the Shannon capacity formula for bandwidth.', 'B = R / log₂(1 + 10^(SNRdB/10))',
            f'The required rate is {320*n} bits per second.|Divide by log₂(1 + 10^1.5) to find the bandwidth.',
            'Shannon–Hartley theorem', 'Shannon%E2%80%93Hartley_theorem', 1)
        add('Unknown Half-Life', 3, 1, seismic+'A calibration test takes 3 minutes per event in sequence. Activity at the end of the test is 60% of its initial value. What is the half-life in minutes?',
            -3*n/math.log2(.6), 'min', 'Solve the exponential decay equation for its half-life.', 'T½ = −t / log₂(A/A₀)',
            f'The full test lasts {3*n} minutes.|Divide the negative duration by log₂(0.60).',
            'Half-life', 'Half-life', 1)
        add('Peak Flux Change', 0, 0, solar+'By what percentage does the highest reading exceed the lowest?',
            100*(max(flux)/min(flux)-1), '%', 'The smaller value is the baseline.', 'Δ% = 100 × (max − min) / min',
            f'The range is {max(flux)-min(flux)} sfu.|Divide by {min(flux)} and multiply by 100.',
            'Percent change', 'Relative_change', 0)
        p = sum(x>mean for x in flux)/7
        q = .8*p+.1*(1-p)
        add('Asymmetric Solar Link', 4, 3, solar+'Pick a day uniformly and send a one for a reading strictly above the mean, otherwise zero. The channel flips 20% of ones and 10% of zeros. Calculate mutual information in bits.',
            entropy(q)-p*entropy(.2)-(1-p)*entropy(.1), 'bits', 'Weight the two conditional entropies by input probabilities.',
            'I = H₂(0.8p + 0.1(1−p)) − p H₂(0.2) − (1−p) H₂(0.1)',
            f'The mean is {mean:.5f} sfu, giving an input one probability p of {p:.6f}.|The output one probability is {q:.6f}.|Subtract the weighted noise entropy from the output entropy.',
            'Mutual information', 'Mutual_information', 0)
        return rows

    samples = 100
    duration = 15
    size = n*samples*duration*3*2
    add('Seismic Buffer', 2, 1, seismic+f'A recorder keeps {duration} seconds per event at {samples} samples/s on each of three axes. Each sample uses 16 bits per axis. How many bytes are needed without headers?',
        size, 'bytes', 'Convert each 16-bit value into two bytes.', 'bytes = events × seconds × rate × axes × bytes per value',
        f'Each event has {duration*samples*3} values.|Multiply by 2 bytes and then by {n} events.', 'Sampling', 'Sampling_(signal_processing)', 1)

    watts = 12
    minutes = 4
    add('Station Energy', 0, 0, seismic+f'A network spends {minutes} minutes processing each event at {watts} W. How much energy does processing use in total?',
        n*watts*minutes/60, 'Wh', 'Convert minutes to hours.', 'E = P × t',
        f'Total processing takes {n*minutes} minutes.|Divide by 60 and multiply by {watts} W.', 'Watt-hour', 'Kilowatt-hour', 1)

    choices = n
    task = 'one ID per event'
    add('Event Addresses', 4, 0, seismic+f'You need {task}. How many bits must each fixed-width binary ID have at minimum?',
        math.ceil(math.log2(choices)), 'bits required', 'Count how many distinct codes are needed.', 'b = ⌈log₂ N⌉',
        f'There are {choices} codes to represent.|Take the base-2 logarithm and round up.', 'Binary logarithm', 'Binary_logarithm', 1)

    half = 6
    delay = 5
    add('Calibration Clock', 3, 2, seismic+f'A lab replays each event in {delay} minutes, sequentially with no gaps. Its calibration source has a half-life of {half} hours. What percentage of the initial activity remains at the end?',
        100*2**(-n*delay/(60*half)), '%', 'Express the replay time in half-lives.', 'A% = 100 × 2^(−t/T½)',
        f'The replay takes {n*delay} minutes. One half-life is {half*60} minutes.|Divide the duration by that half-life and use its negative as the exponent of 2. Multiply by 100.',
        'Half-life', 'Half-life', 1)

    delta = 4.5
    add('Seismic Energy Ratio', 0, 1, f'The largest earthquake magnitude in the USGS weekly feed on {day} was {peak:g}. Model radiated energy as proportional to 10^(1.5 M). How many times as much energy does this event radiate as a magnitude {delta:g} event?',
        10**(1.5*(peak-delta)), '×', 'The proportionality constant cancels.', 'E₁ / E₂ = 10^(1.5 × (M₁ − M₂))',
        f'The magnitude difference is {peak-delta:.2f}.|Multiply this difference by 1.5 and raise 10 to that power.',
        'Magnitude and energy', 'https://www.usgs.gov/programs/earthquake-hazards/earthquake-magnitude-energy-release-and-shaking-intensity', 1)

    error = .01
    p = sum(x>mean for x in flux)/7
    q = p*(1-error)+(1-p)*error

    add('Solar Telemetry', 4, 3, solar+f'Choose a day uniformly. A transmitter sends a one if flux strictly exceeds the mean, otherwise zero. The bit independently flips with probability {error}. Find the mutual information between input and output.',
        entropy(q)-entropy(error), 'bits', 'Calculate the probability of receiving a one, including flips in both directions.',
        'I = H₂(p(1−e)+(1−p)e) − H₂(e),  H₂(x) = −x log₂ x − (1−x) log₂(1−x)',
        f'The mean is {mean:.5f} sfu. The fraction above it is {p:.6f}.|After flips, the probability of a one is {q:.6f}.|Subtract the binary entropy of {error} from the output entropy.',
        'Mutual information', 'Mutual_information', 0)
    return rows


def build(today, flux, mags, index=None):
    """Rotate two additional subjects through each set, keeping seven puzzles."""
    rows = base_set(today, flux, mags)
    week = today - timedelta(days=today.weekday())
    n, peak = len(mags), max(flux)
    stamp = str(today)
    source = f'The USGS weekly feed on {stamp} had {n} earthquakes of magnitude 4.5 or higher. '
    radio = f'The peak of the last seven available NOAA radio flux readings on {stamp} was {peak} sfu. '
    if index is None:
        index = (week.toordinal() // 7) % 6
    label = week.strftime('%d %b %Y')

    def replace(slot, title, topic, level, question, answer, unit, hint, formula, steps, concept, article, feed):
        rows[slot] = [title+' · '+label, topic, level, question, round(answer,9), unit, hint, formula,
                      steps, concept, article, SOURCES[feed]]

    if index == 0:
        replace(3, 'Shared Server', 5, 1, source+'Two labs can share a server. Each pays 4 credits alone or half the shared cost of 6 credits. A lab can instead skip its payment and risk a fine of one credit per recorded event. What audit probability in percent makes it indifferent between paying its share and skipping it?',
                300/n, '%', 'Compare the shared payment with the expected fine.', '3 = p N',
                f'Paying costs 3 credits. The fine is {n} credits if caught.|Divide 3 by the fine and convert to percent.',
                'Mixed strategies', 'Strategy_(game_theory)', 1)
        replace(5, 'Sensor Upgrade', 6, 1, source+'A new detector costs $500 and saves $0.12 per event. Assuming this weekly rate persists, how many whole weeks until the savings cover its price?',
                math.ceil(50000/(12*n)), 'weeks', 'Round up to include the final partial week.', 'weeks = ⌈cost / weekly savings⌉',
                f'The detector saves {12*n} cents per week.|Divide 50,000 cents by the weekly savings and round up.',
                'Break-even analysis', 'Break-even_(economics)', 1)
    elif index == 1:
        replace(3, 'Event Pairs', 7, 0, source+'How many distinct unordered pairs can be chosen from this set, without replacement?',
                n*(n-1)//2, 'pairs', 'Each unordered pair can appear in two orders.', 'C(n,2) = n(n−1)/2',
                f'Choose one of {n} events and then one of the remaining {n-1}.|Divide by two to remove order.',
                'Combinations', 'Combination', 1)
        replace(5, 'Photometer Circuit', 8, 1, radio+'A simulator produces one microampere per sfu into two parallel resistors of 3 kΩ and 6 kΩ. What voltage appears across them?',
                2*peak, 'mV', 'Combine the two conductances.', 'V = I / (1/R₁ + 1/R₂)',
                f'The equivalent resistance is 2 kΩ.|Multiply by {peak} μA to obtain the voltage in millivolts.',
                'Nodal analysis', 'Nodal_analysis', 0)
    elif index == 2:
        replace(3, 'Decay Integral', 9, 1, source+'A model assigns each event a pulse exp(−4t) W for time t ≥ 0 in seconds. If pulse energies add, what is the combined energy integrated to infinity?',
                n/4, 'J', 'Integrate one pulse, then multiply.', 'E = N ∫₀^∞ exp(−4t) dt',
                f'The antiderivative is −exp(−4t)/4, so each pulse integrates to 0.25 J.|Multiply by {n}.',
                'Improper integrals', 'Improper_integral', 1)
        replace(5, 'Redundant Sensors', 10, 1, source+f'A real calibration matrix has {n} columns, one per event. Only three columns are linearly independent and the rest are linear combinations of them. Find its nullity.',
                n-3, 'dimensions', 'The rank is the size of a basis of the column space.', 'nullity = columns − rank',
                f'The three independent columns span the image.|Subtract rank 3 from domain dimension {n}.',
                'Rank–nullity theorem', 'Rank%E2%80%93nullity_theorem', 1)
    elif index == 3:
        replace(3, 'Test Rig', 11, 0, source+'For each event a rig lifts a 2 kg mass vertically through 0.3 m. How much total work against gravity does it do at g = 9.81 m/s²?',
                n*2*.3*9.81, 'J', 'Use the change in gravitational potential energy.', 'W = N m g h',
                f'Each lift requires 5.886 J.|Multiply by {n}.', 'Potential energy', 'Potential_energy', 1)
        replace(5, 'Thermal Drift', 12, 0, source+'Each replay deposits 9 J of heat in a thermally isolated block of mass 0.5 kg and specific heat 900 J/(kg·K). How much does its temperature rise?',
                n/50, 'K', 'Divide the total heat by the block’s heat capacity.', 'ΔT = N Q / (mc)',
                f'The block absorbs {9*n} J.|Divide by the heat capacity of 450 J/K.', 'Specific heat', 'Specific_heat_capacity', 1)
    elif index == 4:
        replace(3, 'Feedback Error', 13, 1, radio+'A stable tracker with unity negative feedback and a DC forward gain of 19 follows a constant reference equal to this peak. What is its steady-state error?',
                peak/20, 'sfu', 'Error equals the reference minus the output.', 'e = r / (1 + G)',
                f'The output equals 19 times the error, so the input equals 20 times the error.|Divide {peak} by 20.',
                'Negative feedback', 'Negative_feedback', 0)
        replace(5, 'Monitor Sampling', 14, 0, source+f'A simulator maps each event to a sinusoid. Its highest frequency is {n} Hz. Find the Nyquist rate.',
                2*n, 'Hz', 'Use twice the maximum frequency.', 'fₙ = 2 fmax',
                f'The highest frequency is {n} Hz.|Double that for the Nyquist rate.', 'Nyquist rate', 'Nyquist_rate', 1)
    return rows


# Every rolling three-week window includes each subject, even if a publisher
# goes offline. Two further slots keep the original live-data challenges.
GROUPS = ((1,8,12,5,10), (0,2,7,9,14), (3,4,6,11,13))
START = date(2026,12,28)


def mixed_set(today, flux, mags, archive):
    turn, cycle = divmod((today - START).days // 7, 3)
    used = {r[11]['key'] for batch in archive.values() for r in batch if isinstance(r[11],dict)}
    previous = {r[3] for batch in archive.values() for r in batch if isinstance(r[11],dict)}
    fallback = {r[1]: r for i in range(6) for r in build(today,flux,mags,i)}
    rows = []
    for topic in GROUPS[cycle]:
        try:
            row = harvest.choose(topic,used)
            if row and row[11]['key'] not in used and row[3] not in previous and row[1]==topic:
                validate_row(row)
                rows.append(row)
                used.add(row[11]['key'])
                previous.add(row[3])
                continue
            print(f'No unused exercise for subject {topic}. Using live data.')
        except (OSError, ValueError, IndexError, harvest.ET.ParseError) as exc:
            print(f'::warning::Skipped changed or unavailable exercise for subject {topic} ({type(exc).__name__}).')
        rows.append(fallback[topic])
    # Each other group supplies one additional subject, rotating each round.
    for offset in range(2):
        topics = GROUPS[(cycle + 1 + offset) % len(GROUPS)]
        rows.append(fallback[topics[(turn + offset) % len(topics)]])
    print('Imported',sum(isinstance(r[11],dict) for r in rows),'exercises in this set.')
    return rows


def validate_row(r):
    if len(r)!=12 or r[1] not in range(15) or r[2] not in range(4):
        raise ValueError('Invalid puzzle')
    if not all(isinstance(r[i],str) and 0<len(r[i])<=800 for i in (0,3,5,6,7,8,9,10)):
        raise ValueError('Invalid text')
    if r[11] not in SOURCES and not harvest.valid_source(r[11]):
        raise ValueError('Invalid exercise source')
    if r[5] in ('proof','worksheet'):
        if r[4] is not None or not isinstance(r[11],dict) or (r[5]=='worksheet' and not r[11].get('solution')):
            raise ValueError('Missing self-assessment information')
    elif not isinstance(r[4], (int,float)) or not math.isfinite(r[4]):
        raise ValueError('Missing numeric answer')


def validate(rows):
    if len(rows) != 7 or len({r[0] for r in rows}) != 7 or len({r[3] for r in rows}) != 7:
        raise ValueError('Incomplete or duplicate set')
    for row in rows:
        validate_row(row)


def run(today):
    key = str(today - timedelta(days=today.weekday()))
    archive = json.loads(ARCHIVE.read_text()) if ARCHIVE.exists() else {}
    if key in archive:
        validate(archive[key])
        print('Set already published for', key)
        return
    rows = mixed_set(today, *observations(today), archive)
    validate(rows)
    archive[key] = rows
    temp = ARCHIVE.with_suffix('.tmp')
    temp.write_text(json.dumps(archive, indent=2, ensure_ascii=False)+'\n')
    os.replace(temp, ARCHIVE)
    print('Added seven puzzles for', key)


if __name__ == '__main__':
    run(datetime.now(timezone.utc).date())
