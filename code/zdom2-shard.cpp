// Implementierung 2 (unabhaengig von Impl. 1):
// Generator: Wachstumsverfahren - aus jedem Baum mit n-1 Knoten durch
// Anhaengen eines Blatts an jeden Knoten Kandidaten erzeugen und per
// kanonischer Zentroid-AHU-Kodierung deduplizieren (iterativ ab n=1).
// Solver: iterative DP ueber erreichbare (Maske,Zug)-Zustaende,
// absteigend nach Popcount ausgewertet (keine Rekursion, kein Alpha-Beta).
// gamma/gamma_t: vollstaendige Teilmengen-Aufzaehlung mit OR-DP ueber
// alle 2^n Teilmengen.
#include <bits/stdc++.h>
using namespace std;

struct Tree {
    vector<pair<int,int>> edges;
    string enc;
};

// AHU-Kodierung des an root gewurzelten Baums (parent ausgeschlossen)
string rootedEnc(int root, int parent, const vector<vector<int>>& adj) {
    vector<string> child;
    for (int nb : adj[root]) if (nb != parent) child.push_back(rootedEnc(nb, root, adj));
    sort(child.begin(), child.end());
    string s = "(";
    for (auto& c : child) s += c;
    s += ")";
    return s;
}

// kanonische Kodierung eines freien Baums ueber sein(e) Zentroid(en)
string canonicalEnc(int n, const vector<pair<int,int>>& edges) {
    vector<vector<int>> adj(n);
    for (auto& e : edges) { adj[e.first].push_back(e.second); adj[e.second].push_back(e.first); }
    // Teilbaumgroessen ab Knoten 0
    vector<int> parent(n, -1), order;
    order.reserve(n);
    vector<int> stack = {0};
    parent[0] = -2;
    while (!stack.empty()) {
        int u = stack.back(); stack.pop_back();
        order.push_back(u);
        for (int nb : adj[u]) if (parent[nb] == -1) { parent[nb] = u; stack.push_back(nb); }
    }
    vector<int> sub(n, 1);
    for (int i = n - 1; i >= 0; --i) {
        int u = order[i];
        for (int nb : adj[u]) if (parent[nb] == u) sub[u] += sub[nb];
    }
    vector<int> centroids;
    for (int u = 0; u < n; ++u) {
        int mx = n - sub[u];
        for (int nb : adj[u]) if (parent[nb] == u) mx = max(mx, sub[nb]);
        if (mx <= n / 2) centroids.push_back(u);
    }
    if (centroids.size() == 1) return rootedEnc(centroids[0], -1, adj);
    // bizentral: zwei Zentroiden, benachbart
    int a = centroids[0], b = centroids[1];
    string e1 = rootedEnc(a, b, adj), e2 = rootedEnc(b, a, adj);
    if (e2 < e1) swap(e1, e2);
    return "{" + e1 + e2 + "}";
}

vector<Tree> genFreeTrees(int n) {
    vector<Tree> cur;
    cur.push_back({{}, "()"});
    for (int sz = 2; sz <= n; ++sz) {
        unordered_map<string, vector<pair<int,int>>> seen;
        seen.reserve(cur.size() * sz * 2);
        for (auto& t : cur) {
            for (int attach = 0; attach < sz - 1; ++attach) {
                auto edges = t.edges;
                edges.emplace_back(attach, sz - 1);
                string enc = canonicalEnc(sz, edges);
                if (seen.find(enc) == seen.end()) seen.emplace(std::move(enc), std::move(edges));
            }
        }
        cur.clear();
        cur.reserve(seen.size());
        for (auto& kv : seen) cur.push_back({kv.second, kv.first});
    }
    return cur;
}

struct Solver2 {
    int n;
    uint32_t full;
    uint32_t closedMask[24], openMask[24];
    vector<int8_t> value;      // (mask<<1|turn) -> Wert, nur fuer besuchte
    vector<int> seenTag;
    int curTag = 0;
    vector<uint32_t> orClosed, orOpen;

    void init(const Tree& t, int n_) {
        n = n_; full = (1u << n) - 1;
        for (int i = 0; i < n; ++i) { closedMask[i] = (1u << i); openMask[i] = 0; }
        for (auto& e : t.edges) {
            closedMask[e.first] |= (1u << e.second);
            closedMask[e.second] |= (1u << e.first);
            openMask[e.first] |= (1u << e.second);
            openMask[e.second] |= (1u << e.first);
        }
        if ((int)value.size() < (1 << (n + 1))) {
            value.assign(1 << (n + 1), 0);
            seenTag.assign(1 << (n + 1), 0);
            curTag = 0;
        }
    }
    // type: 0=Z, 1=g, 2=tg (gleiche Spieldefinition, andere Auswertung)
    int gameValue(int type) {
        uint32_t legal[24], upd[24];
        for (int v = 0; v < n; ++v) {
            legal[v] = (type == 1 ? closedMask[v] : openMask[v]);
            upd[v] = (type == 2 ? openMask[v] : closedMask[v]);
        }
        ++curTag;
        vector<int> states;
        states.reserve(1 << 15);
        vector<int> stack;
        stack.push_back(0); // mask=0, turn=0
        seenTag[0] = curTag;
        while (!stack.empty()) {
            int key = stack.back(); stack.pop_back();
            states.push_back(key);
            uint32_t mask = (uint32_t)key >> 1;
            int turn = key & 1;
            uint32_t undom = ~mask & full;
            for (int v = 0; v < n; ++v) if (legal[v] & undom) {
                uint32_t nm = mask | upd[v];
                if (nm == full) continue; // Endzustand, Wert 0
                int nkey = (int)((nm << 1) | (uint32_t)(turn ^ 1));
                if (seenTag[nkey] != curTag) { seenTag[nkey] = curTag; stack.push_back(nkey); }
            }
        }
        sort(states.begin(), states.end(), [](int a, int b){
            return __builtin_popcount((uint32_t)a >> 1) > __builtin_popcount((uint32_t)b >> 1);
        });
        for (int key : states) {
            uint32_t mask = (uint32_t)key >> 1;
            int turn = key & 1;
            uint32_t undom = ~mask & full;
            int best = (turn == 0 ? 100 : -1);
            uint32_t seenMask[24]; int ns = 0;
            for (int v = 0; v < n; ++v) if (legal[v] & undom) {
                uint32_t nm = mask | upd[v];
                bool dup = false;
                for (int i = 0; i < ns; ++i) if (seenMask[i] == nm) { dup = true; break; }
                if (dup) continue;
                seenMask[ns++] = nm;
                int sub = (nm == full) ? 0 : value[(nm << 1) | (uint32_t)(turn ^ 1)];
                int val = 1 + sub;
                if (turn == 0) best = min(best, val); else best = max(best, val);
            }
            value[key] = (int8_t)best;
        }
        return value[0];
    }
    // gamma und gamma_t per vollstaendiger Teilmengen-Aufzaehlung
    pair<int,int> coverValues() {
        int N = 1 << n;
        if ((int)orClosed.size() < N) { orClosed.assign(N, 0); orOpen.assign(N, 0); }
        orClosed[0] = 0; orOpen[0] = 0;
        int bestG = n, bestT = n;
        for (int s = 1; s < N; ++s) {
            int b = __builtin_ctz((uint32_t)s);
            int prev = s & (s - 1);
            orClosed[s] = orClosed[prev] | closedMask[b];
            orOpen[s] = orOpen[prev] | openMask[b];
            int pc = __builtin_popcount((uint32_t)s);
            if (pc < bestG && orClosed[s] == full) bestG = pc;
            if (pc < bestT && orOpen[s] == full) bestT = pc;
        }
        return {bestG, bestT};
    }
};

int main(int argc, char** argv) {
    if (argc < 2) { cerr << "usage: zdom2 n [outfile [shardIdx shardCount]]\n"; return 1; }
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
        Solver2 solver;
        #pragma omp for schedule(dynamic, 64)
        for (size_t j = 0; j < idx.size(); ++j) {
            size_t i = idx[j];
            solver.init(trees[i], n);
            Res r;
            r.enc = trees[i].enc;
            r.zg = solver.gameValue(0);
            r.g = solver.gameValue(1);
            r.tg = solver.gameValue(2);
            auto cv = solver.coverValues();
            r.gam = cv.first; r.gamt = cv.second;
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
