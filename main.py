#!/usr/bin/env python3
"""A dog reviews everyday life, one line at a time.

The program keeps a small field notebook of candidate Yelp reviews.
Each candidate is built from the parts a real review needs -- a star
rating, an everyday subject, the evidence a dog would actually gather
(smells, snacks, chases, belly rubs) and a closing verdict -- then the
candidates are scored the way a reader would weigh them:

  * dog logic first: verdicts driven by noses and stomachs beat
    verdicts a human would give;
  * then the last clause: it should re-read the evidence, not merely
    repeat it, so reversals and reframings score;
  * then economy: one line, no wasted clauses;
  * and the stars must be part of the joke, explained or contradicted
    by the evidence rather than pasted on.

The winner is written to /output/entry.txt (override with $OUTPUT_PATH
for local runs).  The gate is 1-200 characters of UTF-8 text.
"""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Review:
    stars: int            # 1..5, rendered as filled/empty stars
    subject: str          # the everyday place, person or object
    evidence: str         # what the dog noticed, in dog priorities
    verdict: str          # closing clause; should re-read the evidence
    dog_signals: tuple    # nose/stomach/chase/rub motives in the text
    star_logic: bool      # True when the rating itself is argued for

    def render(self) -> str:
        rating = "★" * self.stars + "☆" * (5 - self.stars)
        return f"{rating} {self.subject}: {self.evidence} — {self.verdict}"


# The notebook.  Subjects are ordinary; the priorities are not human.
NOTEBOOK = [
    Review(
        stars=2,
        subject="Bath time",
        evidence="warm water, belly rubs, then they wash off the "
                 "dead-frog perfume I spent all morning earning",
        verdict="two stars for the hands, none for destroying my art",
        dog_signals=("smell", "belly rubs", "earned scent"),
        star_logic=True,
    ),
    Review(
        stars=5,
        subject="Toddler",
        evidence="drops cheese from a great height, throws the ball "
                 "badly, smells like milk and naps in my bed",
        verdict="finally, a human who understands the assignment",
        dog_signals=("snacks", "fetch", "smell", "bed"),
        star_logic=False,
    ),
    Review(
        stars=2,
        subject="The vet",
        evidence="a treat, then a needle, then another treat",
        verdict="I respect the sandwich; I do not respect being the filling",
        dog_signals=("treats",),
        star_logic=False,
    ),
    Review(
        stars=1,
        subject="Squirrel",
        evidence="advertises itself in my yard daily, climbs where I "
                 "can't, chatters at me from the fence",
        verdict="zero stars for cowardice, one for the cardio",
        dog_signals=("chase", "yard"),
        star_logic=True,
    ),
    Review(
        stars=3,
        subject="Leash",
        evidence="takes me to every smell in the neighbourhood, then "
                 "drags me home past the best ones",
        verdict="great tour, terrible guide",
        dog_signals=("smell", "walk"),
        star_logic=False,
    ),
    Review(
        stars=5,
        subject="Car window",
        evidence="a wind buffet of a thousand smells, no chewing required",
        verdict="the only restaurant where the menu flies past your face",
        dog_signals=("smell", "snacks"),
        star_logic=False,
    ),
    Review(
        stars=1,
        subject="Treat jar",
        evidence="sits full on the counter, rattles when I stare, "
                 "opens only for 'sit'",
        verdict="a bank that pays one biscuit for public humiliation",
        dog_signals=("snacks", "staring"),
        star_logic=False,
    ),
    Review(
        stars=1,
        subject="Vacuum",
        evidence="eats the floor snacks before I can and screams "
                 "louder than me",
        verdict="I have been replaced by a loud stomach with a cord",
        dog_signals=("snacks", "barking"),
        star_logic=False,
    ),
    Review(
        stars=2,
        subject="Mailman",
        evidence="I bark, he leaves, every single day",
        verdict="either I'm terrifying or this is the worst game of "
                "fetch ever",
        dog_signals=("doorbell duty", "fetch"),
        star_logic=False,
    ),
    Review(
        stars=5,
        subject="Floor cheese",
        evidence="arrived unannounced under the table, aged three "
                 "seconds, gone before anyone could stop me",
        verdict="best restaurant in the house",
        dog_signals=("snacks", "speed"),
        star_logic=False,
    ),
    Review(
        stars=5,
        subject="Grandma",
        evidence="drops food 'by accident', scratches the exact ear "
                 "spot, never says 'off the couch'",
        verdict="would guard her from the vacuum with my life",
        dog_signals=("snacks", "scratches", "couch"),
        star_logic=False,
    ),
]

# Words that betray a human wearing a collar: if a verdict leans on
# these, it is not thinking like a dog.
HUMAN_PRIORITIES = ("price", "parking", "wifi", "service was slow",
                    "ambience", "reservation", "dress code")

# Closing clauses that reframe the evidence instead of summarising it
# tend to contain a turn: a negation, a reclassification, or a price
# put on something priceless.
REVERSAL_MARKERS = ("none for", "zero stars", "terrible", "worst",
                    "replaced", "humiliation", "finally", "only")


def score(review: Review) -> float:
    text = review.render()
    points = 0.0

    # 1. Dog logic, weighed first: distinct canine motives, capped at
    #    three so a shopping list of motives cannot outscore a verdict
    #    that actually argues its stars.
    points += 3.0 * min(len(set(review.dog_signals)), 3)

    # 2. The last clause lands: a reversal marker in the verdict, and
    #    a verdict short enough to hit rather than explain.
    verdict = review.verdict.lower()
    if any(marker in verdict for marker in REVERSAL_MARKERS):
        points += 4.0
    if len(review.verdict) <= 60:
        points += 2.0

    # 3. One line, no wasted clauses: reward the 120-180 character
    #    band where setup and punchline both fit, tax comma sprawl.
    length = len(text)
    if 120 <= length <= 180:
        points += 3.0
    elif length > 200:
        points -= 20.0  # outside the gate entirely
    points -= 0.5 * max(0, text.count(",") - 3)

    # 4. Stars as part of the joke.
    if review.star_logic:
        points += 3.0

    # A human's priorities anywhere in the text sink it.
    lowered = text.lower()
    points -= 5.0 * sum(word in lowered for word in HUMAN_PRIORITIES)
    return points


def best_review() -> str:
    ranked = sorted(NOTEBOOK, key=lambda r: (score(r), -len(r.render())),
                    reverse=True)
    winner = ranked[0].render()
    assert "\n" not in winner, "a one-line review stays one line"
    assert 1 <= len(winner) <= 200, "outside the 1-200 character gate"
    return winner


def main() -> None:
    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    # Write the file only; never remove the output directory itself,
    # which the grader may own.
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(best_review() + "\n")


if __name__ == "__main__":
    main()
