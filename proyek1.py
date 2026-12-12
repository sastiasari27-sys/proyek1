from functools import lru_cache

#  BAGIAN I : PROYEK A
class PenjadwalanGudang:
    def __init__(self, data_tugas):
        self.durasi = {k: v[0] for k, v in data_tugas.items()}
        self.prasyarat = {k: tuple(v[1]) for k, v in data_tugas.items()}
        self.penerus = {k: [] for k in data_tugas}
        for tugas, daftar in self.prasyarat.items():
            for p in daftar:
                self.penerus[p].append(tugas)

    # ---------- Topological sort: Kahn ----------
    def urutan_kahn(self):
        sisa_prasyarat = {k: len(v) for k, v in self.prasyarat.items()}
        siap = [k for k, n in sisa_prasyarat.items() if n == 0]
        urutan = []
        while siap:
            aktif = siap.pop(0)
            urutan.append(aktif)
            for lanjut in self.penerus[aktif]:
                sisa_prasyarat[lanjut] -= 1
                if sisa_prasyarat[lanjut] == 0:
                    siap.append(lanjut)
        if len(urutan) != len(self.durasi):
            raise RuntimeError("Terdapat siklus: urutan topologis tidak ada")
        return urutan

    # ---------- Topological sort: DFS ----------
    def urutan_dfs(self):
        sedang, tuntas, hasil = set(), set(), []

        def telusuri(node):
            if node in sedang:
                raise RuntimeError("Terdapat siklus (back edge)")
            if node in tuntas:
                return
            sedang.add(node)
            for nxt in self.penerus[node]:
                telusuri(nxt)
            sedang.discard(node)
            tuntas.add(node)
            hasil.insert(0, node)        

        for node in self.durasi:
            telusuri(node)
        return hasil

    # ---------- CPM ----------
    def hitung_cpm(self):
        @lru_cache(maxsize=None)
        def mulai_awal(t):
            return max((selesai_awal(p) for p in self.prasyarat[t]), default=0)

        @lru_cache(maxsize=None)
        def selesai_awal(t):
            return mulai_awal(t) + self.durasi[t]

        total = max(selesai_awal(t) for t in self.durasi)

        @lru_cache(maxsize=None)
        def selesai_akhir(t):
            return min((mulai_akhir(s) for s in self.penerus[t]), default=total)

        @lru_cache(maxsize=None)
        def mulai_akhir(t):
            return selesai_akhir(t) - self.durasi[t]

        tabel = {}
        for t in self.durasi:
            tabel[t] = {
                "ES": mulai_awal(t), "EF": selesai_awal(t),
                "LS": mulai_akhir(t), "LF": selesai_akhir(t),
                "slack": mulai_akhir(t) - mulai_awal(t),
            }
        return total, tabel

    def semua_jalur(self):
        awal = [t for t in self.durasi if not self.prasyarat[t]]
        akhir = {t for t in self.durasi if not self.penerus[t]}
        hasil = []

        def jelajah(t, rute):
            if t in akhir:
                hasil.append((rute, sum(self.durasi[x] for x in rute)))
                return
            for nxt in self.penerus[t]:
                jelajah(nxt, rute + [nxt])

        for a in awal:
            jelajah(a, [a])
        return sorted(hasil, key=lambda x: -x[1])

#  BAGIAN II : PROYEK B
class JaringanDistribusi:
    def __init__(self, ruas):
        self.simpul = sorted({a for a, _, _ in ruas} | {b for _, b, _ in ruas})
        self.tetangga = {s: [] for s in self.simpul}
        for a, b, jam in ruas:
            self.tetangga[a].append((b, jam))

    def dijkstra(self, asal, tampilkan=True):
        tak_hingga = float("inf")
        jarak = {s: tak_hingga for s in self.simpul}
        induk = {s: None for s in self.simpul}
        jarak[asal] = 0
        belum_final = set(self.simpul)
        nomor = 0

        while belum_final:
            terpilih = min(belum_final, key=lambda s: jarak[s])
            if jarak[terpilih] == tak_hingga:
                break
            belum_final.remove(terpilih)
            nomor += 1
            if tampilkan:
                print(f"  Langkah {nomor}: simpul {terpilih} final, jarak = {jarak[terpilih]}")

            for tujuan, jam in self.tetangga[terpilih]:
                if tujuan not in belum_final:
                    continue
                kandidat = jarak[terpilih] + jam
                if kandidat < jarak[tujuan]:
                    if tampilkan:
                        print(f"      {terpilih}->{tujuan}: {jarak[terpilih]}+{jam}={kandidat}  (lebih kecil, diperbarui)")
                    jarak[tujuan], induk[tujuan] = kandidat, terpilih
                elif tampilkan:
                    print(f"      {terpilih}->{tujuan}: {jarak[terpilih]}+{jam}={kandidat}  (tidak lebih kecil dari {jarak[tujuan]})")
        return jarak, induk

    @staticmethod
    def susun_rute(induk, tujuan):
        rute = []
        while tujuan is not None:
            rute.insert(0, tujuan)
            tujuan = induk[tujuan]
        return rute

#  PROGRAM UTAMA
if __name__ == "__main__":
    proyek_a = PenjadwalanGudang({
        "T1": (3, []),
        "T2": (5, ["T1"]),
        "T3": (4, ["T1"]),
        "T4": (6, ["T2", "T3"]),
        "T5": (7, ["T1"]),
        "T6": (4, ["T2", "T5"]),
        "T7": (3, ["T4", "T6"]),
    })

    print("BAGIAN I - PROYEK A")
    print("Urutan Kahn :", " > ".join(proyek_a.urutan_kahn()))
    print("Urutan DFS  :", " > ".join(proyek_a.urutan_dfs()))

    total, tabel = proyek_a.hitung_cpm()
    print(f"\n{'Tugas':<7}{'Dur':>4}{'ES':>5}{'EF':>5}{'LS':>5}{'LF':>5}{'Slack':>7}  Status")
    for t in sorted(tabel):
        d = tabel[t]
        status = "KRITIS" if d["slack"] == 0 else "ada slack"
        print(f"{t:<7}{proyek_a.durasi[t]:>4}{d['ES']:>5}{d['EF']:>5}{d['LS']:>5}{d['LF']:>5}{d['slack']:>7}  {status}")
    print(f"\nWaktu penyelesaian tercepat : {total} hari")
    print("Seluruh jalur:")
    for rute, panjang in proyek_a.semua_jalur():
        tanda = "  <- jalur kritis" if panjang == total else ""
        print(f"   {' > '.join(rute)} = {panjang} hari{tanda}")

    print("\nBAGIAN II - PROYEK B")
    ruas_dasar = [("A", "B", 4), ("A", "C", 2), ("B", "C", 1), ("B", "D", 5),
                  ("C", "D", 8), ("C", "E", 10), ("D", "G", 6), ("E", "G", 3)]
    for judul, jam_de in (("Kondisi normal (D->E = 2 jam)", 2),
                          ("Skenario dinamis (D->E = 7 jam)", 7)):
        print(f"\n[{judul}]")
        jaringan = JaringanDistribusi(ruas_dasar + [("D", "E", jam_de)])
        jarak, induk = jaringan.dijkstra("A")
        rute = jaringan.susun_rute(induk, "G")
        print(f"  Rute tercepat A ke G : {' > '.join(rute)}")
        print(f"  Waktu tempuh         : {jarak['G']} jam")