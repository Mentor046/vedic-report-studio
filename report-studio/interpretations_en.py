#!/usr/bin/env python3
"""English interpretation templates - Vedic Report Studio (overseas version)

Design (same combination method as the Japanese version):
- Instead of writing every planet x sign combination individually, each
  reading paragraph is composed from a "planet base text" plus a "sign base
  text", keeping the data volume realistic while covering all placements.
- Style is unified around tendency language ("tends to ...", "themes often
  ..."). No outcome guarantees and no definitive predictions are used
  anywhere (no "will definitely", "guaranteed", "you will become rich", etc.).
- The Moon's nakshatra has a dedicated set of base readings (27 lunar
  mansions). Other bodies get a short nakshatra note (name + ruler).
"""

# ---------------------------------------------------------------- Planets
# Planet base text: the life area the body symbolises and the angle of reading.
PLANET_BASE_EN = {
    "Sun": "The Sun represents one's sense of purpose and how the core self is expressed. "
           "In this area of life, themes often centre on clarifying one's intentions and taking "
           "responsibility, and the person tends to grow by standing by their own decisions.",
    "Moon": "The Moon represents the mind, everyday emotional security, and the flow of feelings. "
            "In this area of life, themes often revolve around emotional steadiness and closeness "
            "with familiar people, and the person tends to seek comfort in a calm, familiar rhythm.",
    "Mars": "Mars represents drive, initiative, and the energy to push things forward. "
            "In this area of life, themes often involve how challenges are taken on and how energy "
            "is balanced, and the person tends to learn through direct, hands-on engagement.",
    "Mercury": "Mercury represents thinking, speech, learning, and how information is handled. "
               "In this area of life, themes often centre on communication and on organising ideas, "
               "and the person tends to approach matters in an analytical, curious way.",
    "Jupiter": "Jupiter represents growth, learning, values, and an expanding worldview. "
               "In this area of life, themes often involve a long-term perspective and finding meaning "
               "in experience, and the person tends to look for the bigger picture.",
    "Venus": "Venus represents affection, aesthetic sense, and what brings joy within relationships. "
             "In this area of life, themes often centre on harmony and on honouring one's own tastes, "
             "and the person tends to value comfort and mutual warmth in close connections.",
    "Saturn": "Saturn represents persistence, responsibility, and what is built slowly over time. "
              "In this area of life, themes often involve patience and steady, realistic effort, "
              "and the person tends to favour durable results over quick wins.",
    "Rahu": "Rahu is a point associated with strong interest, an appetite for expansion, and the urge "
            "to step into new worlds. In this area of life, themes often involve curiosity about "
            "unusual experiences and a hunger for growth, and the person tends to be drawn toward "
            "the unfamiliar.",
    "Ketu": "Ketu is a point associated with release, introspection, and the detachment that comes "
            "from past experience. In this area of life, themes often involve loosening attachments "
            "and seeing to the essence of things, and the person tends to step back and observe "
            "before engaging.",
    "Lagna": "The Lagna (Ascendant) represents one's overall presence and the starting point from "
             "which life is approached. The quality of this sign tends to appear in the impression "
             "one makes on others and in the style with which new undertakings are begun.",
}

# ---------------------------------------------------------------- Signs
# Sign base text: how the sign's quality colours the planet's themes.
SIGN_BASE_EN = {
    "Aries": "A body in Aries tends to take on a quality of starting quickly and carving a path through one's own effort.",
    "Taurus": "A body in Taurus tends to value the senses and stability, building form slowly and steadily.",
    "Gemini": "A body in Gemini tends to carry a light, curious quality that expands through information and exchange.",
    "Cancer": "A body in Cancer tends to carry an emotional quality that seeks to protect close people and a place of safety.",
    "Leo": "A body in Leo tends to carry a quality of expressing oneself distinctly and engaging with a strong presence.",
    "Virgo": "A body in Virgo tends to carry a careful quality of refining details and improving things in practical ways.",
    "Libra": "A body in Libra tends to carry a quality of seeking harmony and fairness, and of balancing within relationships.",
    "Scorpio": "A body in Scorpio tends to carry a concentrated quality of engaging deeply and not letting go easily.",
    "Sagittarius": "A body in Sagittarius tends to carry a quality of seeking wider horizons and ideas, and of exploring freely.",
    "Capricorn": "A body in Capricorn tends to carry a quality of building steadily toward goals and giving things a social form.",
    "Aquarius": "A body in Aquarius tends to carry an individual quality drawn to original viewpoints and new systems.",
    "Pisces": "A body in Pisces tends to carry a soft quality of receiving things through empathy and imagination.",
}

# ---------------------------------------------------------------- Nakshatras
# Base readings for the 27 nakshatras (mainly used for the Moon's nakshatra).
# Rulers follow the traditional Vimshottari dasha allocation.
NAKSHATRA_INFO_EN = {
    "Ashwini": ("Ketu", "themes often involve quick recovery and the spark needed to begin something new."),
    "Bharani": ("Venus", "themes often involve the capacity to carry responsibility and to nurture things with patience."),
    "Krittika": ("Sun", "themes often involve a sharpness that cuts through to the essence of a matter."),
    "Rohini": ("Moon", "themes often involve a nurturing quality and a sensitivity to beauty and abundance."),
    "Mrigashira": ("Mars", "themes often involve a searching curiosity and a posture of quiet pursuit."),
    "Ardra": ("Rahu", "themes often involve deepening one's thinking through change and challenge."),
    "Punarvasu": ("Jupiter", "themes often involve resilience and the ability to return to one's starting point and begin again."),
    "Pushya": ("Saturn", "themes often involve a nourishing, devoted posture built on steady effort."),
    "Ashlesha": ("Mercury", "themes often involve insight into what lies beneath the surface and the wisdom to untangle complexity."),
    "Magha": ("Ketu", "themes often involve connection to roots and tradition, and what is inherited."),
    "Purva Phalguni": ("Venus", "themes often involve rest, enjoyment, and creative pleasure."),
    "Uttara Phalguni": ("Sun", "themes often involve the ability to sustain promises and partnerships over time."),
    "Hasta": ("Moon", "themes often involve skill of the hands and the dexterity to shape things with ingenuity."),
    "Chitra": ("Mars", "themes often involve an aesthetic sense for form and close attention to visible results."),
    "Swati": ("Rahu", "themes often involve flexibility and moving independently, like the wind."),
    "Vishakha": ("Jupiter", "themes often involve focus toward a goal and a strong motivation for results."),
    "Anuradha": ("Saturn", "themes often involve friendship, discipline, and the strength to keep going steadily."),
    "Jyeshtha": ("Mercury", "themes often involve the wisdom of experience and sound judgment in positions of responsibility."),
    "Mula": ("Ketu", "themes often involve digging down to the root of a matter and re-examining it from the foundation."),
    "Purva Ashadha": ("Venus", "themes often involve strength in holding to one's convictions and the power to set a current in motion."),
    "Uttara Ashadha": ("Sun", "themes often involve the endurance to leave solid, lasting results over time."),
    "Shravana": ("Moon", "themes often involve the ability to listen, to absorb learning, and to pass it on to others."),
    "Dhanishta": ("Mars", "themes often involve a sense of rhythm shared with one's group and joint endeavours."),
    "Shatabhisha": ("Rahu", "themes often involve healing, inquiry, and approaching problems in one's own original way."),
    "Purva Bhadrapada": ("Jupiter", "themes often involve strong ideals and a quiet inner passion."),
    "Uttara Bhadrapada": ("Saturn", "themes often involve deep calm and the endurance to support others quietly."),
    "Revati": ("Mercury", "themes often involve a gentle, encompassing quality that watches over the endings and beginnings of journeys."),
}

# ---------------------------------------------------------------- Disclaimer
DISCLAIMER_EN = (
    "This report summarises the calculated positions of the celestial bodies based on the birth "
    "information provided, together with a reading within a traditional interpretive framework. "
    "It is offered for personal reflection only. Interpretations represent one perspective, and no "
    "future event or outcome is promised. Where the birth time is not confirmed, time-dependent "
    "elements (such as the Lagna and the houses) are not stated definitively."
)


def planet_interpretation_en(planet_en, sign_en):
    """Build a planet x sign reading from the planet base text + sign base text."""
    head = f"{planet_en} is located in {sign_en}. "
    return head + PLANET_BASE_EN[planet_en] + " " + SIGN_BASE_EN[sign_en]


def lagna_interpretation_en(sign_en):
    """Lagna reading (used only when the birth time is confirmed)."""
    return f"The Lagna is in {sign_en}. " + PLANET_BASE_EN["Lagna"] + " " + SIGN_BASE_EN[sign_en]


def moon_nakshatra_interpretation_en(nakshatra_en, pada):
    """Reading for the Moon's nakshatra."""
    ruler, text = NAKSHATRA_INFO_EN[nakshatra_en]
    return (f"The Moon is placed in the nakshatra {nakshatra_en}, pada {pada}. "
            f"This nakshatra is traditionally ruled by {ruler}, and {text} "
            "The Moon's nakshatra forms a basis for reading patterns of emotional response "
            "and how everyday peace of mind tends to be found.")


def nakshatra_note_en(nakshatra_en):
    """Short nakshatra note for bodies other than the Moon."""
    ruler, _ = NAKSHATRA_INFO_EN[nakshatra_en]
    return f" Its nakshatra is {nakshatra_en} (ruler: {ruler})."
