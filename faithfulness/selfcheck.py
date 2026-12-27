"""Checks the test set itself, with no AI: every wrong approach, transcribed faithfully,
really fails in its intended way. Run: python3 -m faithfulness.selfcheck"""
import sys

from faithfulness.cases import CASES
from scribe import judge

# Hand transcriptions of the four "too slow" approaches, to prove the big test is slow enough.
NAIVE = {
    "range-sums": "int n,q;cin>>n>>q;vector<long long>a(n);for(auto&x:a)cin>>x;while(q--){int l,r;cin>>l>>r;"
                  "long long s=0;for(int i=l-1;i<=r-1;i++)s+=a[i];cout<<s<<'\\n';}",
    "pair-sum-count": "int n;long long k;cin>>n>>k;vector<long long>a(n);for(auto&x:a)cin>>x;long long ans=0;"
                      "for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(a[i]+a[j]==k)ans++;cout<<ans;",
    "inversions": "int n;cin>>n;vector<int>p(n);for(auto&x:p)cin>>x;long long ans=0;"
                  "for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(p[i]>p[j])ans++;cout<<ans;",
    "multiples-in-range": "long long L,R,d;cin>>L>>R>>d;long long c=0;for(long long x=L;x<=R;x++)if(x%d==0)c++;cout<<c;",
}


def main():
    bad = 0
    names = [c["name"] for c in CASES]
    assert len(set(names)) == len(names), "duplicate case names"
    for c in CASES:
        tests = c["tests"] + [g() for g in c["big"]]
        for t in tests:
            c["solve"](t)  # reference must run
        if c["expect"] == judge.WA:
            ok = any(c["wrong_py"](t).split() != c["solve"](t).split() for t in tests)
            why = "wrong steps give a different answer on some test" if ok else "wrong steps pass every test"
        else:
            src = ("#include <bits/stdc++.h>\nusing namespace std;\nint main(){ios::sync_with_stdio(false);"
                   "cin.tie(nullptr);" + NAIVE[c["name"]] + "}\n")
            comp = judge.compile_cpp(src)
            try:
                v = judge.verdict(comp.binary, tests[-1], c["solve"](tests[-1]), c["tl"], 256)
            finally:
                comp.tmp.cleanup()
            ok = v == judge.TLE
            why = f"naive version on the big test: {v}"
        for k in ("correct", "wrong", "vague"):
            assert c[k], f"{c['name']}: no {k} steps"
        bad += not ok
        print(f"{'ok ' if ok else 'BAD'} {c['name']:20} {why}")
    print(f"\n{len(CASES)} cases, {bad} bad")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
