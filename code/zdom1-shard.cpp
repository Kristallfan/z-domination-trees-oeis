// Implementierung 1: Free-Tree-Generator ueber Zentroid-Zerlegung
// (unizentral: Multimenge von Wurzelbaeumen als Zweige; bizentral: Paar),
// Solver: rekursives Minimax mit Memoisation ueber Dominiert-Masken,
// gamma/gamma_t per Branch-and-Bound.
#include <bits/stdc++.h>
using namespace std;

// ---------- Wurzelbaeume ----------
struct Rooted { int sz; vector<int> children; string enc; };
vector<Rooted> rooted;                 // global, nach Groesse aufsteigend
vector<vector<int>> rootedBySize;      // ids pro Groesse

void genRootedUpTo(int maxSz) {
    rootedBySize.assign(maxSz + 1, {});
    // Groesse 1
    rooted.push_back({1, {}, "()"});
    rootedBySize[1].push_back(0);
    vector<int> cur;
    function<void(int,int,int)> rec = [&](int remaining, int minId, int target) {
        if (remaining == 0) {
            Rooted r; r.sz = target; r.children = cur;
            vector<string> ce;
            for (int c : cur) ce.push_back(rooted[c].enc);
            sort(ce.begin(), ce.end());
            r.enc = "(";
            for (auto& s : ce) r.enc += s;
            r.enc += ")";
            rootedBySize[target].push_back((int)rooted.size());
            rooted.push_back(std::move(r));
            return;
        }
        for (int id = minId; id < (int)rooted.size(); ++id) {
            int s = rooted[id].sz;
            if (s > remaining) break; // ids nach Groesse sortiert
            cur.push_back(id);
            rec(remaining - s, id, target);
            cur.pop_back();
        }
    };
    for (int target = 2; target <= maxSz; ++target) {
        cur.clear();
        rec(target - 1, 0, target);
    }
}

// ---------- Freie Baeume ----------
struct Tree {
    int n;
    vector<pair<int,int>> edges;
    string enc; // kanonische Kodierung (Zentroid-AHU)
};

int addRooted(int id, int parent, int& nextNode, vector<pair<int,int>>& edges) {
    int me = nextNode++;
    if (parent >= 0) edges.emplace_back(parent, me);
    for (int c : rooted[id].children) addRooted(c, me, nextNode, edges);
    return me;
}

vector<Tree> genFreeTrees(int n) {
    int branchLimit = (n - 1) / 2; // unizentral
    genRootedUpTo(max(branchLimit, n / 2));
    vector<Tree> trees;
    // unizentral: Multimengen von Zweigen, Summe n-1, jeder <= branchLimit
    vector<int> cur;
    function<void(int,int)> rec = [&](int remaining, int minId) {
        if (remaining == 0) {
            Tree t; t.n = n;
            int nextNode = 1; // Knoten 0 = Zentroid
            vector<string> be;
            for (int id : cur) { addRooted(id, 0, nextNode, t.edges); be.push_back(rooted[id].enc); }
            sort(be.begin(), be.end());
            t.enc = "(";
            for (auto& s : be) t.enc += s;
            t.enc += ")";
            trees.push_back(std::move(t));
            return;
        }
        for (int id = minId; id < (int)rooted.size(); ++id) {
            int s = rooted[id].sz;
            if (s > branchLimit) break;
            if (s > remaining) break;
            cur.push_back(id);
            rec(remaining - s, id);
            cur.pop_back();
        }
    };
    if (n >= 2) rec(n - 1, 0);
    // bizentral (n gerade): Paar von Wurzelbaeumen der Groesse n/2
    if (n % 2 == 0) {
        auto& ids = rootedBySize[n / 2];
        for (size_t i = 0; i < ids.size(); ++i)
            for (size_t j = i; j < ids.size(); ++j) {
                Tree t; t.n = n;
                int nextNode = 0;
                int a = addRooted(ids[i], -1, nextNode, t.edges);
                int b = addRooted(ids[j], -1, nextNode, t.edges);
                t.edges.emplace_back(a, b);
                string e1 = rooted[ids[i]].enc, e2 = rooted[ids[j]].enc;
                if (e2 < e1) swap(e1, e2);
                t.enc = "{" + e1 + e2 + "}";
                trees.push_back(std::move(t));
            }
    }
    return trees;
}

// ---------- Solver ----------
struct Solver {
    int n;
    uint32_t full;
    uint32_t closedMask[24], openMask[24];
    // Memo: (mask<<1|turn) -> Wert+1, 0 = unbekannt; visited zum Zuruecksetzen
    vector<int8_t> memo;
    vector<int> visited;
    // Spielparameter
    uint32_t legalMask[24], updateMask[24];

    void init(const Tree& t) {
        n = t.n; full = (n == 32 ? 0xFFFFFFFFu : ((1u << n) - 1));
        for (int i = 0; i < n; ++i) { closedMask[i] = (1u << i); openMask[i] = 0; }
        for (auto& e : t.edges) {
            closedMask[e.first] |= (1u << e.second);
            closedMask[e.second] |= (1u << e.first);
            openMask[e.first] |= (1u << e.second);
            openMask[e.second] |= (1u << e.first);
        }
        if ((int)memo.size() < (1 << (n + 1))) memo.assign(1 << (n + 1), 0);
    }
    int gameRec(uint32_t mask, int turn) {
        if (mask == full) return 0;
        int key = (int)((mask << 1) | (uint32_t)turn);
        int8_t m = memo[key];
        if (m) return m - 1;
        uint32_t cand[24]; int nc = 0;
        uint32_t undom = ~mask & full;
        for (int v = 0; v < n; ++v) {
            if (legalMask[v] & undom) cand[nc++] = mask | updateMask[v];
        }
        sort(cand, cand + nc);
        nc = (int)(unique(cand, cand + nc) - cand);
        // Reihenfolge: Dominator grosse Masken zuerst, Staller kleine
        sort(cand, cand + nc, [&](uint32_t a, uint32_t b){
            int pa = __builtin_popcount(a), pb = __builtin_popcount(b);
            return turn == 0 ? pa > pb : pa < pb;
        });
        int best = (turn == 0 ? 100 : -1);
        for (int i = 0; i < nc; ++i) {
            int val = 1 + gameRec(cand[i], turn ^ 1);
            if (turn == 0) { if (val < best) best = val; if (best == 1) break; }
            else { if (val > best) best = val; }
        }
        memo[key] = (int8_t)(best + 1);
        visited.push_back(key);
        return best;
    }
    // type: 0 = Z (legal open, update closed), 1 = g (legal closed, update closed),
    //       2 = tg (legal open, update open)
    int gameValue(int type) {
        for (int v = 0; v < n; ++v) {
            legalMask[v] = (type == 1 ? closedMask[v] : openMask[v]);
            updateMask[v] = (type == 2 ? openMask[v] : closedMask[v]);
        }
        visited.clear();
        int val = gameRec(0, 0);
        for (int k : visited) memo[k] = 0;
        return val;
    }
    // gamma (total=false) / gamma_t (total=true): Branch-and-Bound
    int bestCover;
    uint32_t coverMask[24];
    void coverRec(uint32_t mask, int chosen) {
        if (mask == full) { if (chosen < bestCover) bestCover = chosen; return; }
        uint32_t undom = ~mask & full;
        int maxGain = 1;
        for (int v = 0; v < n; ++v) {
            int g = __builtin_popcount(coverMask[v] & undom);
            if (g > maxGain) maxGain = g;
        }
        int lb = ( __builtin_popcount(undom) + maxGain - 1) / maxGain;
        if (chosen + lb >= bestCover) return;
        int u = __builtin_ctz(undom);
        // Kandidaten: v, die u ueberdecken
        int cand[24]; int nc = 0;
        for (int v = 0; v < n; ++v) if (coverMask[v] & (1u << u)) cand[nc++] = v;
        sort(cand, cand + nc, [&](int a, int b){
            return __builtin_popcount(coverMask[a] & undom) > __builtin_popcount(coverMask[b] & undom);
        });
        for (int i = 0; i < nc; ++i) coverRec(mask | coverMask[cand[i]], chosen + 1);
    }
    int coverValue(bool total) {
        for (int v = 0; v < n; ++v) coverMask[v] = total ? openMask[v] : closedMask[v];
        // Greedy-Obergrenze
        uint32_t mask = 0; int cnt = 0;
        while (mask != full) {
            int bv = -1, bg = -1;
            for (int v = 0; v < n; ++v) {
                int g = __builtin_popcount(coverMask[v] & ~mask & full);
                if (g > bg) { bg = g; bv = v; }
            }
            mask |= coverMask[bv]; ++cnt;
        }
        bestCover = cnt;
        coverRec(0, 0);
        return bestCover;
    }
};

int main(int argc, char** argv) {
    if (argc < 2) { cerr << "usage: zdom1 n [outfile [shardIdx shardCount]]\n"; return 1; }
    int n = atoi(argv[1]);
    int shardIdx = (argc >= 5 ? atoi(argv[3]) : 0);
    int shardCount = (argc >= 5 ? atoi(argv[4]) : 1);
    if (shardCount < 1 || shardIdx < 0 || shardIdx >= shardCount) { cerr << "bad shard\n"; return 1; }
    auto t0 = chrono::steady_clock::now();
    vector<Tree> trees = genFreeTrees(n);
    sort(trees.begin(), trees.end(), [](const Tree& a, const Tree& b){ return a.enc < b.enc; });
    vector<size_t> idx;
    for (size_t i = 0; i < trees.size(); ++i)
        if ((int)(i % (size_t)shardCount) == shardIdx) idx.push_back(i);
    auto t1 = chrono::steady_clock::now();
    struct Res { string enc; int zg, g, tg, gam, gamt; };
    vector<Res> results(idx.size());
    #pragma omp parallel
    {
        Solver solver;
        #pragma omp for schedule(dynamic, 64)
        for (size_t j = 0; j < idx.size(); ++j) {
            size_t i = idx[j];
            solver.init(trees[i]);
            Res r;
            r.enc = trees[i].enc;
            r.zg = solver.gameValue(0);
            r.g = solver.gameValue(1);
            r.tg = solver.gameValue(2);
            r.gam = solver.coverValue(false);
            r.gamt = solver.coverValue(true);
            results[j] = std::move(r);
        }
    }
    auto t2 = chrono::steady_clock::now();
    long long c585=0,c586=0,c587=0,c588=0,c589=0;
    for (auto& r : results) {
        if (r.zg == r.g) ++c585;
        if (r.zg == r.tg) ++c586;
        if (r.zg == r.gam) ++c587;
        if (r.zg > r.gamt) ++c588;
        if (r.zg < r.gamt) ++c589;
    }
    double genS = chrono::duration<double>(t1-t0).count();
    double solveS = chrono::duration<double>(t2-t1).count();
    cout << "n=" << n << " shard=" << shardIdx << "/" << shardCount
         << " trees=" << results.size() << " total_trees=" << trees.size()
         << " A339585=" << c585 << " A339586=" << c586 << " A339587=" << c587
         << " A339588=" << c588 << " A339589=" << c589
         << " gen_s=" << fixed << setprecision(3) << genS
         << " solve_s=" << solveS << "\n";
    if (argc >= 3) {
        sort(results.begin(), results.end(), [](const Res& a, const Res& b){ return a.enc < b.enc; });
        ofstream out(argv[2]);
        for (auto& r : results)
            out << r.enc << "\t" << r.zg << " " << r.g << " " << r.tg << " " << r.gam << " " << r.gamt << "\n";
    }
    return 0;
}
