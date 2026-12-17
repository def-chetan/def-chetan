import json, datetime as dt, urllib.request

def fetch_calendar(login, token):
    to = dt.datetime.utcnow().replace(microsecond=0)
    frm = to - dt.timedelta(days=364)
    q = """query($l:String!,$f:DateTime!,$t:DateTime!){user(login:$l){contributionsCollection(from:$f,to:$t){
      contributionCalendar{totalContributions weeks{firstDay contributionDays{weekday date contributionCount contributionLevel}}}}}}"""
    body = json.dumps({"query": q, "variables": {"l": login, "f": frm.isoformat() + "Z", "t": to.isoformat() + "Z"}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", body,
        {"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-assets"})
    return json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
