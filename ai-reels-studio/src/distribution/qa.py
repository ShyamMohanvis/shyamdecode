"""QA rules for distribution inputs and preview payloads."""
import re
from urllib.parse import urlsplit


def https(url):
    try:
        o=urlsplit(url)
        return o.scheme=="https" and bool(o.hostname and "." in o.hostname) and not (
            o.username or o.password or o.query or o.fragment or any(c.isspace() for c in url))
    except (ValueError,TypeError,AttributeError):
        return False


def source_url(url):
    # Marketplace identifies an extension using the itemName query parameter.
    if isinstance(url, str) and re.fullmatch(
        r"https://marketplace\.visualstudio\.com/items\?itemName=[A-Za-z0-9-]+\.[A-Za-z0-9-]+", url
    ):
        return True
    return https(url)


def blockers(brief, packages):
    errors=[]
    episode=brief["episode"]
    r=brief["resource"]
    if r["episode"]!=episode or r["keyword"]!=brief["cta_keyword"]:
        errors.append("Resource episode or keyword mismatch")
    if not re.fullmatch(r"[A-Z0-9]+(?: [A-Z0-9]+)*",brief["cta_keyword"]):
        errors.append("Invalid CTA keyword")
    if not r.get("public_url") or not https(r["public_url"]):
        errors.append("Public guide URL absent or invalid")
    if r["mode"]=="dm" and r["test_status"]!="passed":
        errors.append("Spoken DM promise requires confirmed delivery")
    if r.get("public_access_verified") is not True:
        errors.append("Public guide access is unverified")
    if any(not source_url(x["url"]) for x in brief["official_resources"]):
        errors.append("Invalid official URL")
    for c in brief["claims"]:
        if c["status"] not in ("documented","verified","illustrative"):
            errors.append("Claim needs verification: "+c["text"])
        if not source_url(c["source"]) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",c["date"]):
            errors.append("Claim missing dated primary source")
    for platform,meta in packages.items():
        titles=meta.get("titles",[])
        if len({title.casefold().strip() for title in titles})!=len(titles):
            errors.append(f"{platform}: duplicate title")
        if platform in ("instagram","youtube") and len(titles)!={"instagram":3,"youtube":5}[platform]:
            errors.append(f"{platform}: wrong title count")
        if platform=="youtube" and (any(len(t)>100 for t in titles) or len(meta["description"].encode())>5000):
            errors.append("YouTube metadata exceeds configured limits")
        if platform=="instagram" and (len(meta["long_caption"])>2200 or len(meta["hashtags"])>5):
            errors.append("Instagram metadata exceeds preview budget")
        blob=str(meta).casefold()
        if any(s in blob for s in ("guaranteed viral","completely free","automatic dm","guaranteed income")):
            errors.append(f"{platform}: unsupported promise")
    if not brief.get("safe_area_review"):
        errors.append("Video overlay and caption placement review pending")
    return errors
