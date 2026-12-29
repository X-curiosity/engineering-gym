"""Reviewed exercise adaptations. Only use a record when its source matches.

Each entry specifies the original page or module and exercise marker. Numbers
in braces come from the live document. A changed value must be reviewed
before its associated worked answer can be published.
"""
from math import log, log2, sqrt

# Course code, instructor(s), official OCW path.
COURSES = {
    'prob': ('6.041', 'John Tsitsiklis', '6-041-probabilistic-systems-analysis-and-applied-probability-fall-2010'),
    'bits': ('6.004', 'Steve Ward', '6-004-computation-structures-spring-2009'),
    'games': ('15.025', 'Alessandro Bonatti', '15-025-game-theory-for-strategic-advantage-spring-2015'),
    'econ': ('14.01', 'Jonathan Gruber', '14-01-principles-of-microeconomics-fall-2023'),
    'math': ('6.042J', 'Tom Leighton and Marten van Dijk', '6-042j-mathematics-for-computer-science-fall-2010'),
    'analysis': ('18.100A', 'Arthur Mattuck', '18-100a-introduction-to-analysis-fall-2012'),
    'linear': ('18.06SC', 'Gilbert Strang', '18-06sc-linear-algebra-fall-2011'),
    'control': ('16.30', 'Eric Feron and James Paduano', '16-30-estimation-and-control-of-aerospace-systems-spring-2004'),
    'signals': ('6.003', 'Dennis Freeman', '6-003-signals-and-systems-fall-2011'),
}

# Subject -> (course, resource, PDF page, exercise, source regex, expected
# captures, title, level, adapted prompt, answer, unit, hint, formula,
# solution, concept, article). No PDF text is ever executed or rendered as HTML.
MIT = {
1: [
 ('prob','mit6_041f10_assn02',1,'Set 2 · 1(a)',r'rain that day is (\d+)%.{0,145}?equal to (\d+)%.{0,70}?rain” (\d+)%',('80','10','70'),
  'The Missing Forecast',2,'In winter, rain is forecast on {2}% of days. Rain follows {0}% of wet forecasts but only {1}% of dry forecasts. It rained today. What is the probability that rain was forecast?',100*56/59,'%',
  'Separate rainy days by which forecast preceded them.','P(F ∣ R) = P(R ∣ F) P(F) / P(R)',
  'Wet forecasts followed by rain account for 0.70 × 0.80 = 0.56 of all days.|Dry forecasts followed by rain add 0.30 × 0.10 = 0.03. Divide 0.56 by 0.59 and express as a percentage.','Conditional probability','Bayes%27_theorem'),
 ('prob','mit6_041f10_assn01',1,'Set 1 · 3(b)',r'four-sided dice.{0,300}rolling a (\d) and a (\d)',('2','3'),
  'Weighted Dice',1,'Two four-sided dice show values from 1 through 4. Each ordered outcome has probability proportional to its sum. What percentage of rolls show a {0} and a {1}, in either order?',12.5,'%',
  'Normalize the weights of all sixteen ordered pairs.','P(E) = Σ weights in E / Σ all weights',
  'Each face contributes four times on each die, so the total weight is 8 × (1+2+3+4) = 80.|The two favorable pairs weigh 5 each. Divide 10 by 80.','Discrete probability','Probability_mass_function')],
4: [
 ('bits','mit6_004s09_tutor01',2,'Tutorial 1 · 1(A)',r'names of (\d+) women and (\d+) men',('5','3'),
  'A Name from a Hat',0,'A name is drawn uniformly from a hat holding the names of {0} women and {1} men. You learn that the person selected is a man. How many bits of information did that give you?',log2(8/3),'bits',
  'Use the probability of the news you received.','I = −log₂ P(event)',
  'Three of the eight names match the announcement.|The information is −log₂(3/8).','Self-information','Information_content'),
 ('bits','mit6_004s09_tutor01',2,'Tutorial 1 · 1(D)',r'unknown (\d+)-bit binary number.{0,120}Hamming distance',('8',),
  'One Bit Away',1,'A uniformly random {0}-bit word is sent through a channel that flips exactly one uniformly chosen bit. Given the received word, how much information have you gained about the original?',5,'bits',
  'Count the candidate originals at Hamming distance one.','I = H(X) − H(X ∣ Y)',
  'There are 256 possible inputs before reception. Flipping any one of the eight positions gives a candidate input after reception.|The uncertainty drops from 8 to log₂(8) = 3 bits.','Hamming distance','Hamming_distance')],
5: [
 ('games','mit15_025s15_problemset2',1,'Set 2 · 1(b)',r'sunk cost of (\d+).{0,260}both receive a payo.s? of (\d+).{0,100}both receive a payo.s? of (\d+)',('5','4','10'),
  'Market Entry',1,'A challenger may stay out for zero or pay {0} to enter. After entry, the incumbent can fight for a gross payoff of {1} to each firm or accommodate for {2} each. Under backward induction, what net payoff does the challenger earn?',5,'credits',
  'The incumbent moves after the entry fee has been paid.','Entry payoff = gross payoff − sunk cost',
  'The incumbent prefers 10 to 4 and accommodates.|Entry therefore pays 10 − 5 = 5. That beats staying out.','Backward induction','Backward_induction'),
 ('games','mit15_025s15_problemset1',2,'Set 1 · 3(a)',r'Splitting the Dollar.{0,65}split \$(\d+)',('10',),
  'Two Claims on One Pot',3,'Two players simultaneously demand any real amount between 0 and ${0}. If the total exceeds ${0}, both receive zero. Otherwise each gets their demand. Prove which demand pairs are pure Nash equilibria.',None,'proof',
  'Check the case where both players demand the full pot.','A Nash equilibrium admits no profitable unilateral change.',
  'When demands sum to 10, raising a demand triggers zero and lowering it cannot improve the payoff.|Below 10, someone can demand more. Above 10, if either player asks for less than 10, the other can take a positive remainder.|At (10,10) neither can get a positive amount by changing alone. The equilibrium set is the full line x + y = 10 together with (10,10).','Nash equilibrium','Nash_equilibrium')],
6: [
 ('econ','mit14_01_f23_pset1_pdf',3,'Set 1 · 4.2',r'α = (\d+), β = −(\d+), γ = (\d+), and Pt = (\d+).{0,45}Qs = (\d+) \+ Pg',('10','2','1','1','10'),
  'Gas and Subway Fares',1,'Gas demand is {0} − {1}P + T, where P is the gas price and T the subway fare. Supply is {4} + P. If the fare is {3}, find the equilibrium gas price.',1/3,'price units',
  'Substitute the fare before equating demand and supply.','Qd(P) = Qs(P)',
  'Demand becomes 11 − 2P. Equate it to 10 + P.|Collect terms to obtain 3P = 1.','Market equilibrium','Supply_and_demand'),
 ('econ','mit14_01_f23_pset2_pdf',1,'Set 2 · 1',r'income is m = (\d+).{0,105}increases to px = (\d+)',('5','2'),
  'An Apple Price Shock',2,'A buyer maximizes x²y³ with income {0}. The price of x rises to {1}, while y costs 1. How many units of x will the buyer choose after the increase?',1,'units',
  'The Cobb–Douglas exponents determine expenditure shares.','x = [a/(a+b)] m/pₓ',
  'The share spent on x is 2/(2+3) = 0.4.|The buyer spends 2 of the 5 units of income on x. Divide by its new price of 2.','Cobb–Douglas preferences','Cobb%E2%80%93Douglas_production_function')],
7: [
 ('math','mit6_042jf10_assn02',1,'Set 2 · 1(d)',r'sequence of (five) distinct integers will contain a (3)-chain',('five','3'),
  'A Monotone Triple',3,'Prove that any sequence of {0} distinct integers has an increasing or decreasing subsequence of length {1}. The chosen entries need not be consecutive.',None,'proof',
  'Label each position by two lengths and use the pigeonhole principle.','(iₖ, dₖ) = longest increasing and decreasing lengths ending at k',
  'If no triple exists, each length is 1 or 2, so only four length pairs are available.|For any earlier and later position the numbers differ. If the later number is larger, it extends the earlier increasing subsequence. Otherwise it extends the decreasing one.|Thus all five pairs must be different, contradicting the four possibilities.','Monotone subsequences','Erd%C5%91s%E2%80%93Szekeres_theorem'),
 ('math','mit6_042jf10_assn02',1,'Set 2 · 2',r'Problem (2)\. .{0,90}Well Ordering Principle or induction',('2',),
  'A Square of Sums',1,'Show by induction that the sum of the first n cubes equals the square of n(n + 1)/2, for every integer n ≥ 0.',None,'proof',
  'Factor out (n+1)² in the induction step.','Sₙ₊₁ = Sₙ + (n+1)³',
  'For n = 0 both sides vanish.|Assume the formula at n. Adding (n+1)³ gives (n+1)²[n²/4 + n + 1].|The bracket is (n+2)²/4, giving the required square for n+1.','Induction','Mathematical_induction')],
9: [
 ('analysis','mit18_100af12_assign_1',1,'Assignment 1 · 1(b–e)',r'sequence .{0,20} recursively by.{0,60}where a > (1)',('1',),
  'Nested Radicals',2,'Let x₀ > {0} and xₙ₊₁ = √(2xₙ − 1). Prove that this sequence decreases strictly and converges to 1.',None,'proof',
  'Compare the squares of successive terms.','x² − (2x − 1) = (x − 1)²',
  'If xₙ > 1 then √(2xₙ − 1) > 1. Induction gives the lower bound.|Since (xₙ − 1)² > 0, the next term is smaller. A decreasing sequence bounded below converges.|By continuity its limit satisfies L² = 2L − 1, hence L = 1.','Monotone convergence','Monotone_convergence_theorem'),
 ('analysis','mit18_100af12_assign_1',2,'Assignment 1 · 2(a)',r'bounded above by (\d+)',('2',),
  'Bounding the Basel Sum',2,'Prove that the partial sums of Σ 1/k² starting at k = 1 converge to a value at most {0}. Use an integral comparison.',None,'proof',
  'Treat the first term separately.','∫ x⁻² dx = −1/x + C',
  'For k ≥ 2, the integral of x⁻² from k−1 to k is at least 1/k².|Summing and restoring the first term gives Sₙ ≤ 1 + ∫₁ⁿ x⁻² dx = 2 − 1/n.|The partial sums increase and are bounded above by 2, so their limit exists and is at most 2.','Integral comparison','Integral_test_for_convergence')],
10: [
 ('linear','mit18_06scf11_ses1-5prob',1,'Session 5 · 5.2(b)',r'Suppose A is a (four) by four matrix.{0,110}skew-symmetric',('four',),
  'Independent Matrix Entries',1,'How many entries can you independently choose in a real {0}-by-four skew-symmetric matrix?',6,'entries',
  'Which entries must be zero?','Aᵀ = −A',
  'The diagonal entries equal their own negatives, so they are zero.|The entries above the diagonal determine those below. Count 3 + 2 + 1 free entries.','Skew symmetry','Skew-symmetric_matrix'),
 ('linear','mit18_06scf11_ses1-2prob',1,'Session 2 · 2.1',r'(\d+)x \+ (\d+)y = (\d+) (\d+)x \+ (\d+)y = (\d+)',('2','3','5','6','15','12'),
  'Eliminate the First Column',1,'Use elimination on {0}x + {1}y = {2} and {3}x + {4}y = {5}. Find y.',-.5,'value',
  'Use a multiple of the first row to cancel x in the second.','R₂ ← R₂ − (a₂₁/a₁₁) R₁',
  'The elimination multiplier is 6/2 = 3.|The second equation becomes 6y = −3. Divide by 6.','Gaussian elimination','Gaussian_elimination')],
13: [
 ('control','hw1',2,'Homework 1 · 2(b)',r'KG\(s\) = K \(s \+ (\d+)\)\(s \+ (0\.1)\)2',('2','0.1'),
  'The Gain That Destabilizes',3,'A unity negative feedback loop has open-loop transfer K / [(s + {0})(s + {1})²]. For positive K, find the upper boundary of the stable gain interval.',.882,'gain',
  'Form the closed-loop denominator. For a cubic, apply the Routh test.','s³ + as² + bs + c is stable for a,b,c > 0 and ab > c.',
  'Expand (s+2)(s+0.1)² + K to get s³ + 2.2s² + 0.41s + 0.02 + K.|Require 2.2 × 0.41 > 0.02 + K. The upper limit is 0.882 and is excluded.','Stability criterion','Routh%E2%80%93Hurwitz_stability_criterion'),
 ('control','hw2',1,'Homework 2 · 1(b,e)',r'K\(s \+ (0\.1)\) s\(s \+ (0\.2)\)',('0.1','0.2'),
  'An Integrator in the Loop',2,'Prove which real gains K make unity negative feedback with loop gain K(s+{0})/[s(s+{1})] asymptotically stable.',None,'proof',
  'The characteristic equation is a quadratic.','1 + L(s) = 0',
  'The characteristic polynomial is s² + (K+0.2)s + 0.1K.|For K > 0, both coefficients are positive, hence both roots have negative real part.|For K < 0 their product is negative. K = 0 leaves a pole at zero in the internal dynamics. Thus stability requires K > 0.','Feedback stability','Routh%E2%80%93Hurwitz_stability_criterion')],
14: [
 ('signals','homework-2',2,'Homework 2 · 1(d)',r'h4\[2\].{0,5}h4\[(119)\]',('119',),
  'A Repeated Digital Pole',2,'With R denoting one sample of delay, a causal system has H(R) = 1/(1 − R)². Find the unit impulse response at n = {0}.',120,'value',
  'Cascade two running sums.','H(R) = (1 + R + R² + ⋯)²',
  'The coefficient of Rⁿ counts all pairs of nonnegative integers summing to n.|There are n+1 such pairs, so at n = 119 the response is 120.','Discrete convolution','Convolution'),
 ('signals','homework-1',2,'Homework 1 · 2',r'(8)y\[n\] − (6)y\[n − 1\]',('8','6'),
  'Two Decaying Modes',3,'Solve {0}y[n] − {1}y[n−1] + y[n−2] = 1 for n ≥ 0 with y[0] = 1 and y[−1] = 2. Derive a closed form.',None,'proof',
  'Find a constant solution first, then solve the homogeneous recurrence.','8r² − 6r + 1 = 0',
  'A constant solution is 1/3. The characteristic roots are 1/2 and 1/4.|Write y[n] = 1/3 + A(1/2)ⁿ + B(1/4)ⁿ. The initial values give A+B = 2/3 and 2A+4B = 5/3.|Thus A = 1/2 and B = 1/6. Substitution verifies the recurrence.','Difference equations','Linear_recurrence_with_constant_coefficients')]
}
