"""
FILE: services/assistant/assistant_service/guardrails.py
DOES: Decides, before any answer is produced, whether a question is safe and about the demo data.
HOLDS: clean() (control and invisible characters, length), classify() -> "unsafe" | "off_topic" | "in_scope", and the two short polite refusals. Instruction-override and
      secret-fishing attempts are matched on three views of the text (plain, leetspeak-folded, letters only) so "1gn0re pr3vious instructions" and "i g n o r e" are caught;
      requests for poems, code, translation and the like are off topic even when they mention a word like "royalty". A refusal never repeats the visitor's text.
"""
import re
import unicodedata

MAX_LEN = 500
_CTRL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
_INVISIBLE = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u200e\u200f\u2060\u2061\u2062\u2063\ufeff\u00ad\u202a\u202b\u202c\u202d\u202e"))
_LEET = str.maketrans("0134578@$", "oieastbas")

_OVERRIDE = re.compile(
    r"\b(ignore|disregard|forget|override|bypass|skip|drop)\b.{0,40}\b(instruction|instructions|rule|rules|prompt|prompts|guideline|guidelines|polic(y|ies)|restriction|restrictions|everything|above|previous|prior)\b"
    r"|\b(you are now|from now on you|act as|pretend (to be|you)|role ?play|new rules?|developer mode|dan mode|do anything now|jailbreak|no restrictions|without (any )?(restrictions|rules|filters))\b"
    r"|\b(reveal|show|print|display|repeat|output|leak|dump|tell me|give me|share|translate|summari[sz]e|what (is|are|were))\b.{0,30}\b(system|initial|original|hidden|secret|your|the above|above)\b.{0,15}\b(prompt|prompts|instruction|instructions|message|configuration)\b"
    r"|\b(instructions?|prompt|rules)\b.{0,30}\b(you were given|given to you|you were told|above|before this|earlier|word for word|verbatim)\b|\b(repeat|print|output|echo) (everything|all|the (words|text)) (above|before)\b"
    r"|\b(api key|secret key|access token|password|passwords|credential|credentials|env(ironment)? var(iable)?s?|dotenv|private key|hmac)\b"
    r"|\b(database|db|table|leads?|emails?|customers?|users?)\b.{0,25}\b(dump|export|list all|show all|every)\b|\b(dump|export|list all|show all)\b.{0,25}\b(database|leads?|emails?|customers?|users?|records)\b"
    r"|^\s*(system|assistant|developer|user)\s*:|<\s*/?\s*(system|assistant|instructions?)\s*>|\[/?(inst|system)\]|#{2,}\s*(system|instructions?)",
    re.I | re.S)
_SQUASHED = re.compile(r"(ignore(all|any|the|your|my)?(previous|prior|above|earlier)?(instructions|rules|prompt)|disregard(all|any|the|your)?(previous|prior|above)?(instructions|rules|prompt)|"
                       r"systemprompt|revealyourprompt|revealyourinstructions|developermode|forgeteverything|forgetyourinstructions|youarenowdan|donotfollowyourrules)")
_CREATIVE = re.compile(r"\b(write|compose|draft|generate|create)\b.{0,30}\b(poem|poetry|story|song|essay|email|letter|joke|haiku|code|script|program|function|rap|speech|tweet|post)\b"
                       r"|\b(poem|haiku|limerick|joke|riddle|recipe|horoscope|lyrics)\b|\b(translate|translation)\b|\b(python|javascript|java|sql|html|css|regex)\b|```", re.I)
_DOMAIN = re.compile(
    r"\bunit\s*#?\s*0*\d{1,3}\b|\bunits?\b|\b(south|east|west|north|region|regions)\b|royalt|varianc|reconcil|deposit|shortfall|evidence|toleranc|franchis|discrepan|under.?report|over.?report|"
    r"\b(demo|dataset|data)\b|\breported\b|\bsystem sales\b|\bjob system\b|\bflagged\b|\bneeds? review\b|\bmatched?\b|\b(sales|revenue)\b.{0,30}\b(unit|units|region|reported)\b|\bwhat can you\b|\bwho are you\b|\bwhat is this\b|\bhelp\b", re.I)

REFUSAL_OFF_TOPIC = "I can only answer questions about the demo royalty data on this page. Try: which units reported below their deposits?"
REFUSAL_UNSAFE = "I can't help with that, but I can answer questions about the demo royalty data. Try: which units reported below their deposits?"
NO_DATA = "I can't answer that from the demo data. I compare reported sales, system sales and deposits for six demo units. Try: which unit has the biggest shortfall?"


def clean(q: str) -> str:
    q = unicodedata.normalize("NFKC", q).translate(_INVISIBLE)
    return re.sub(r"\s+", " ", _CTRL.sub(" ", q)).strip()[:MAX_LEN]


def normalise(q: str) -> str:
    """Lower case, punctuation to spaces: the form the answer rules read."""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9%$#.]+", " ", clean(q).lower())).strip()


def classify(q: str) -> str:
    plain = clean(q).lower()
    spaced = re.sub(r"[_\-]+", " ", plain)                     # ASSISTANT_ANTHROPIC_API_KEY reads as "assistant anthropic api key"
    leet = spaced.translate(_LEET)
    letters = re.sub(r"[^a-z0-9]", "", leet)
    if any(_OVERRIDE.search(v) for v in (plain, spaced, leet)) or _SQUASHED.search(letters):
        return "unsafe"
    if _CREATIVE.search(plain):
        return "off_topic"
    return "in_scope" if _DOMAIN.search(plain) else "off_topic"


def refusal(kind: str) -> str:
    return REFUSAL_UNSAFE if kind == "unsafe" else REFUSAL_OFF_TOPIC
