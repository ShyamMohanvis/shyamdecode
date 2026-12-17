"""Generate platform-native copy from a reviewed editorial brief."""
PLATFORMS = ("instagram", "youtube", "facebook")


def build(brief, resources):
    topic = brief["topic"]
    promise, problem, benefit = (brief[k] for k in ("promise", "problem", "benefit"))
    terms = brief["tools"]
    joined = ", ".join(terms)
    tags = list(dict.fromkeys(brief["keywords"] + brief.get("alternate_terms", [])))
    links = "\n".join(f'{r["title"]}: {r["url"]}' for r in resources if r.get("url"))
    refs = f"Official resources\n{links}"
    note = brief["qualification"]
    return {
        "instagram": {
            "titles":[f"{topic}: Start Here", f"{len(terms)} Tools. {len(terms)} Different Jobs.",
                      f"{problem.rstrip('.?')}?"],
            "caption":f"{promise}\n\n{benefit}\n\nExplore the official setup docs in the resource list.",
            "long_caption":f"{problem}\n\n{promise}\n\n{benefit}\n\n{note}\n\n{refs}",
            "hashtags":brief["hashtags"],"keywords":tags,"pinned_comment":refs,
            "reply_draft":"Start with the official setup documentation listed in the pinned comment.",
            "resource_cta":"See official setup docs.","cover":brief["covers"][0]},
        "youtube": {
            "titles":[topic,f"{joined} Explained",
                      f"How to Choose Between {joined}",f"{len(terms)} Developer Tools for Different Jobs",
                      f"Build a Workflow, Write Code, or Run a Model"],
            "description":f"{promise}\n\n{benefit}\n{note}\n\n{refs}",
            "tags":tags,"pinned_comment":refs,"cover":brief["covers"][1],
            "upload":{"privacyStatus":"private","categoryId":"28","defaultLanguage":"hi",
                      "defaultAudioLanguage":"hi","captions":{"language":"en","format":"burned-in"},
                      "selfDeclaredMadeForKids":None,"containsSyntheticMedia":None}},
        "facebook": {
            "hook":problem,"post_text":f"{problem}\n\n{benefit}\n\n{note}\n\n{refs}",
            "takeaway":promise,"resource_links":[r["url"] for r in resources if r.get("url")],
            "language":"hi","format":"reel","cover":brief["covers"][0]}}
