"""Collect public issue identifiers for independent review. No model calls, patches or issue bodies saved."""
import argparse
from datetime import datetime, timezone, timedelta
from pathlib import Path
import json
import re
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0,str(Path(__file__).resolve().parent))
from prospective import QUOTAS, locked, read, intake, pin

LANGUAGES = {"JavaScript/TypeScript":"JavaScript", "C#":"C#"}


def stamp(t):
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def query(language, start, end):
    lang = LANGUAGES.get(language,language)
    return f'is:public is:issue label:bug language:"{lang}" created:{stamp(start)}..{stamp(end)}'


def fetch(q,page):
    params=urllib.parse.urlencode(dict(q=q,page=page,per_page=100,sort="created",order="asc"))
    url="https://api.github.com/search/issues?"+params
    req=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json",
                                            "User-Agent":"StarLotus-prospective-review"})
    with urllib.request.urlopen(req,timeout=40) as response:
        data=json.loads(response.read(16_000_000))
    if data["incomplete_results"]:
        raise ValueError("partial search response")
    return data


def candidate(item,language,start,end):
    url=item["html_url"]
    if ("pull_request" in item or not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+/issues/[1-9]\d*",url)
            or not start<intake.moment(item["created_at"])<=end):
        return None
    return dict(issue_url=url,language_hint=language,opened_at=item["created_at"],
                closed_at=item["closed_at"],state=item["state"],reason=item.get("state_reason"))


def collect(root,digest,request=fetch,delay=7):
    protocol,prior=locked(root,digest)
    since=intake.moment(protocol["frozen_at"])
    end=datetime.now(timezone.utc).replace(microsecond=0)
    queue=root/"screening"
    queue.mkdir(mode=0o700,exist_ok=True)
    old={r["issue_url"].lower() for r in prior if r.get("issue_url")}
    summary={}
    calls=0
    for lang in QUOTAS:
        rows={}
        queries=[]
        def scan(start,until):
            nonlocal calls
            q=query(lang,start,until)
            def page(number):
                nonlocal calls
                if calls:
                    time.sleep(delay)
                calls+=1
                return request(q,number)
            result=page(1)
            total=result["total_count"]
            if total>1000:
                if until-start<=timedelta(seconds=2):
                    raise ValueError("search cap exceeded")
                middle=(start+(until-start)/2).replace(microsecond=0)
                scan(start,middle)
                scan(middle+timedelta(seconds=1),until)
                return
            items=list(result["items"])
            for i in range(2,(total+99)//100+1):
                items.extend(page(i)["items"])
            if len({x["html_url"] for x in items})!=total:
                raise ValueError("search changed during pagination")
            queries.append(dict(query=q,count=total))
            for item in items:
                row=candidate(item,lang,since,end)
                if row and row["issue_url"].lower() not in old:
                    rows[row["issue_url"]]=row
        scan(since,end)
        ordered=sorted(rows.values(),key=lambda x:(x["opened_at"],x["issue_url"]))
        summary[lang]=dict(candidates=len(ordered),closed=sum(x["state"]=="closed" for x in ordered))
        pin(queue/(end.strftime("%Y%m%dT%H%M%SZ")+f"-{list(QUOTAS).index(lang)}.json"),
            dict(digest=digest,language=lang,as_of=stamp(end),queries=queries,candidates=ordered))
    return dict(as_of=stamp(end),pending_review=summary,submitted=len(read(root/"issues.json")))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("--digest",required=True)
    args=cli.parse_args()
    print(json.dumps(collect(args.root,args.digest),indent=2))
