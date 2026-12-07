#!/usr/bin/env python3
"""Scrittore di scene: trasforma una trama a "momenti" in una sceneggiatura completa per crea.py,
oppure scrive da solo l'episodio successivo (--continua) partendo dalla fine dell'episodio precedente.

Niente AI: regole di regia (inquadrature, stacchi, seguire chi corre), continuità tra le stanze
(chi esce a destra entra dalla porta giusta nella stanza dopo, gli oggetti restano dove sono stati posati
o in mano a chi li ha presi) e "ricette" di storie comiche (impostazione -> guaio -> tentativo -> peggio ->
svolta -> finale dolce).

Uso:
  python3 cartoni/scrivi.py trama.json                       # trama -> <titolo>.json + storyboard .md
  python3 cartoni/scrivi.py --continua ep1.json [--ricetta nascondino] [--seme 3]
  python3 cartoni/scrivi.py --ricette                        # elenca le ricette
Le stanze vengono da un file "casa" (es. cartone/casa/stanze.json): sfondo, pavimento, ambiente vivo,
porte (dove si va uscendo da un lato) e punti (posti dove stare, salire, posare oggetti).
"""
import argparse
import copy
import json
import random
import re
import sys
from pathlib import Path

OPPOSTO = {"sinistra": "destra", "destra": "sinistra"}


# --------------------------------------------------------------------------------------------- regia
class Regista:
    """Sceglie le inquadrature: mai due uguali di fila, primo piano sulle reazioni, segue chi corre."""

    def __init__(self):
        self.ultima = None

    def camera(self, tipo, su=None, taglio=False, durata=None, **extra):
        alternative = {"vicino": "medio", "medio": "vicino", "primo_piano": "vicino", "largo": "medio",
                       "segui": "segui", "insieme": "medio"}
        chiave = (tipo, su)
        if chiave == self.ultima and tipo in alternative:
            tipo = alternative[tipo]
        self.ultima = (tipo, su)
        cam = {"tipo": tipo}
        if su:
            cam["su"] = su
        if taglio:
            cam["taglio"] = True
        cam.update(extra)
        out = {"camera": cam}
        if durata:
            out["durata_camera"] = durata
        return out


# ------------------------------------------------------------------------------------------- scrittore
class Scrittore:
    def __init__(self, casa, cartella_casa_rel):
        self.casa = casa
        self.stanze = casa["stanze"]
        self.rel = cartella_casa_rel  # percorso della cartella "casa" rispetto alla sceneggiatura
        self.dove = {}     # personaggio -> stanza
        self.da = {}       # personaggio -> stanza da cui è uscito
        self.lato = {}     # personaggio -> come è uscito ("destra", "sinistra", "porta")
        self.x = {}        # personaggio -> x attuale (se in scena)
        self.su = {}       # personaggio -> salito sopra un mobile (sale)
        self.in_mano = {}  # personaggio -> id oggetto
        self.oggetti = {}  # id -> {"tipo", "stanza", "x", "y", "scala"} se posato
        self.tipi = {}     # id -> tipo
        self.storia = []   # righe dello storyboard

    # -- utilità
    def qui(self, pid, stanza):
        return self.dove.get(pid) == stanza

    def nome(self, pid):
        return self.casa["personaggi"].get(pid, {}).get("nome", pid.capitalize())

    def punto(self, stanza, p, default=0.5):
        if isinstance(p, (int, float)):
            return {"x": float(p)}
        return dict(self.stanze[stanza].get("punti", {}).get(p, {"x": default}))

    def porta_verso(self, stanza, verso):
        """Da che lato uscire per andare verso una stanza (anche non vicina: passa dalle altre)."""
        if not verso or verso == stanza:
            return None
        coda, visti = [(stanza, None)], {stanza}
        while coda:
            s, primo = coda.pop(0)
            for lato, info in self.stanze.get(s, {}).get("porte", {}).items():
                v = info.get("verso")
                if not v or v in visti:
                    continue
                if v == verso:
                    return primo or lato
                visti.add(v)
                coda.append((v, primo or lato))
        return None

    def percorso(self, p):
        if isinstance(p, str) and not p.startswith(("/", "..")) and "/" in p:
            return p  # già relativo alla sceneggiatura (come in stanze.json)
        return p

    # -- entrata e uscita con continuità
    def entra(self, pid, stanza, x, R, emozione=None, modo="cammina", insieme=False, ritardo=None):
        da = self.da.get(pid)
        azioni = []
        lato_ingresso = self.porta_verso(stanza, da) if da and da != stanza else None
        if lato_ingresso is None:
            lato_ingresso = OPPOSTO.get(self.lato.get(pid), "destra")
        porte = self.stanze[stanza].get("porte", {})
        a = {"chi": pid}
        if insieme:
            a["insieme"] = True
        if ritardo:
            a["ritardo"] = ritardo
        if emozione:
            a["emozione"] = emozione
        if lato_ingresso == "porta" and "porta" in porte:
            p = porte["porta"]
            a.update({"appare": True, "x": p["x"], "y": p["y"], "suono": "swish"})
            azioni.append(a)
            corsa = {"chi": pid, "va_a": x, "a_y": 0}
            corsa.update(self._modo(modo))
            corsa.update(R.camera("segui", su=pid, zoom=1.2, durata=1.4))
            azioni.append(corsa)
        else:
            a.update({"entra": lato_ingresso, "x": x})
            a.update(self._modo(modo))
            azioni.append(a)
        self.dove[pid] = stanza
        self.x[pid] = x
        if pid in self.in_mano:
            azioni.insert(1, {"chi": pid, "mostra": self.tipi[self.in_mano[pid]], "id": self.in_mano[pid],
                              "scala": 0.7, "in_mano": True, "muto": True, "insieme": True})
        return azioni

    def esce(self, pid, stanza, verso, R, modo="corre", camera=True):
        lato = self.porta_verso(stanza, verso) if verso else None
        if lato is None:
            lato = "destra" if self.x.get(pid, 0.5) >= 0.5 else "sinistra"
        azioni = []
        if self.su.get(pid):
            azioni.append({"chi": pid, "salta": True, "sale": 0})
            self.su[pid] = 0
        porte = self.stanze[stanza].get("porte", {})
        if lato == "porta" and "porta" in porte:
            p = porte["porta"]
            a = {"chi": pid, "va_a": p["x"], "a_y": p["y"]}
            a.update(self._modo(modo))
            azioni += [a, {"chi": pid, "sparisce": True, "pausa": 0.3}]
        else:
            a = {"chi": pid, "esce": lato}
            a.update(self._modo(modo))
            if camera:
                a.update(R.camera("segui", su=pid, durata=1.4))
            azioni.append(a)
        self.lato[pid] = lato
        self.da[pid] = stanza
        self.dove[pid] = "-> " + (verso or "fuori")
        return azioni

    @staticmethod
    def _modo(modo):
        return {"corre": {"veloce": True}, "piedi": {"punta_di_piedi": True, "velocita": 1.7, "muto": True},
                "cammina": {}}.get(modo, {})

    # -- i "momenti": ognuno diventa più azioni con la sua regia
    def momento(self, m, stanza, R, prossima):
        fa = m["fa"]
        chi = m.get("chi")
        A = []
        dsc = ""
        if chi and not self.qui(chi, stanza) and fa not in ("arriva", "torna", "dorme", "esce"):
            A += self.entra(chi, stanza, m.get("x", 0.5), R)

        if fa in ("arriva", "torna") and self.qui(chi, stanza):
            fa = "va"  # è già qui: si sposta e basta
            m = dict(m, a=m.get("a", "centro"))
        if fa in ("arriva", "torna"):
            p = self.punto(stanza, m.get("a", "centro"))
            modo = "piedi" if m.get("di_soppiatto") else ("corre" if m.get("di_corsa") else "cammina")
            if m.get("con"):
                self.in_mano[chi] = m["con"]
                self.tipi.setdefault(m["con"], m.get("tipo", m["con"]))
            A += self.entra(chi, stanza, p["x"], R, m.get("emozione", "furbo" if modo == "piedi" else "felice"),
                            modo, insieme=m.get("insieme", False), ritardo=m.get("ritardo"))
            if modo == "piedi" and "camera" not in A[0]:
                A[0].update(R.camera("segui", su=chi, zoom=1.3, durata=3))
            dsc = f"{self.nome(chi)} arriva" + (" di soppiatto" if modo == "piedi" else "") + \
                  (f" con {self.tipi.get(m['con'], m.get('con'))} in mano" if m.get("con") else "")

        elif fa == "va":
            p = self.punto(stanza, m["a"])
            a = {"chi": chi, "va_a": p["x"]}
            a.update(self._modo("piedi" if m.get("di_soppiatto") else "corre" if m.get("di_corsa") else "cammina"))
            A.append(a)
            self.x[chi] = p["x"]
            if p.get("sale"):
                A.append({"chi": chi, "salta": True, "sale": p["sale"], "durata_salto": 0.8})
                self.su[chi] = p["sale"]
            dsc = f"{self.nome(chi)} va verso {m['a']}"

        elif fa == "posa":
            og = m.get("oggetto") or self.in_mano.get(chi)
            p = self.punto(stanza, m.get("su", "tazza"))
            y = p.get("y", 0)
            A.append({"chi": chi, "guarda": "destra" if p["x"] > self.x.get(chi, 0.5) else "sinistra",
                      "posa_oggetto": {"id": og, "x": p["x"], "y": y}, "suono": "plop", "pausa": 0.5,
                      **R.camera("punto", x=p["x"], y=0.52, zoom=1.5, taglio=True, durata=1.2)})
            self.in_mano.pop(chi, None)
            self.oggetti[og] = {"stanza": stanza, "x": p["x"], "y": y}
            dsc = f"{self.nome(chi)} appoggia {self.tipi.get(og, og)} su {m.get('su', 'tazza')} (dettaglio)"

        elif fa in ("gusta", "annusa"):
            A.append({"chi": chi, "guarda": "camera", "emozione": "beato", "gesto": "annusa",
                      "durata": m.get("durata", 2.2), **R.camera("vicino", su=chi, durata=2.2)})
            dsc = f"{self.nome(chi)} annusa beata (inquadratura vicina)"

        elif fa == "ruba":
            og = m["oggetto"]
            dove_og = self.oggetti.get(og, {})
            px = dove_og.get("x", 0.6)
            A.append({"chi": chi, "guarda": "camera", "emozione": "furbo", "pausa": 0.5,
                      **R.camera("primo_piano", su=chi, taglio=True, durata=0.9)})
            sale = dove_og.get("y", 0)
            punto_sale = next((v.get("sale") for v in self.stanze[stanza].get("punti", {}).values()
                               if v.get("sale") and abs(v["x"] - px) < 0.08), None)
            if punto_sale:
                A.append({"chi": chi, "salta": True, "sale": punto_sale, "guarda": "sinistra" if px < self.x[chi] else "destra",
                          **R.camera("medio", su=chi, durata=1.6)})
                A.append({"chi": chi, "insieme": True, "ritardo": 0.8, "prende": og})
                A.append({"chi": chi, "salta": True, "sale": 0})
            else:
                A.append({"chi": chi, "va_a": px, "punta_di_piedi": True, "muto": True})
                A.append({"chi": chi, "prende": og, "pausa": 0.3})
            self.in_mano[chi] = og
            self.oggetti.pop(og, None)
            self.x[chi] = px
            if m.get("scappa", True):
                A += self.esce(chi, stanza, prossima, R, "corre")
                A[-1].update({"suono": "swish"})
            dsc = f"{self.nome(chi)} ruba {self.tipi.get(og, og)} e scappa"

        elif fa in ("si_accorge", "scopre"):
            A.append({"chi": chi, "guarda": m.get("verso", "destra"), "pausa": 0.4})
            A.append({"chi": chi, "emozione": "sorpreso", "suono": "stupore", "guarda": "camera", "pausa": 1.0,
                      **R.camera("primo_piano", su=chi, taglio=True, durata=1.2)})
            A.append({"chi": chi, "emozione": m.get("poi", "arrabbiato"), "guarda": m.get("verso", "destra"), "pausa": 0.6})
            dsc = f"{self.nome(chi)} se ne accorge: primo piano sorpreso, poi {m.get('poi', 'arrabbiata')}"

        elif fa == "insegue":
            dietro = m["dietro"]
            if not self.qui(dietro, stanza):
                A += self.entra(dietro, stanza, m.get("x", 0.8), R, "ride", "corre")
                A[0].update(R.camera("segui", su=dietro, zoom=1.25, durata=1.6))
            if not self.qui(chi, stanza):
                A += self.entra(chi, stanza, m.get("x2", 0.55), R, "arrabbiato", "corre", insieme=True, ritardo=0.5)
            if m.get("cade"):
                A.append({"chi": chi, "cade": 2.4, "suono": "tonfo", **R.camera("vicino", su=chi, taglio=True, durata=1.4)})
                A.append({"chi": dietro, "insieme": True, "ritardo": 0.6, "guarda": chi, "emozione": "ride",
                          "suono": "risatina", **R.camera("insieme", durata=1.4)})
            A += self.esce(dietro, stanza, prossima, R, "corre", camera=False)
            A.append({"chi": chi, "emozione": "arrabbiato", "pausa": 0.3})
            A += self.esce(chi, stanza, prossima, R, "corre")
            dsc = f"{self.nome(chi)} insegue {self.nome(dietro)}" + (" e cade a gambe all'aria" if m.get("cade") else "") + \
                  " (la camera segue chi corre)"

        elif fa == "cade":
            A.append({"chi": chi, "cade": 2.4, "suono": "tonfo", **R.camera("vicino", su=chi, taglio=True, durata=1.4)})
            dsc = f"{self.nome(chi)} scivola e cade"

        elif fa == "cerca":
            A.append({"chi": chi, "guarda": "sinistra", "pausa": 0.5, **R.camera("largo", durata=2)})
            A.append({"chi": chi, "guarda": "destra", "pausa": 0.5})
            A.append({"chi": chi, "guarda": "camera", "emozione": m.get("emozione", "triste"), "pausa": 0.8,
                      **R.camera("vicino", su=chi, durata=1.5)})
            dsc = f"{self.nome(chi)} si guarda intorno, non trova niente"

        elif fa == "idea":
            A.append({"chi": chi, "gesto": "pensa", "durata": 1.4})
            A.append({"chi": chi, "emozione": "felice", "effetto": "stelline", "muto": True, "suono": "ding",
                      "gesto": "evviva", "durata": 1.0, **R.camera("primo_piano", su=chi, taglio=True, durata=1.1)})
            dsc = f"{self.nome(chi)} pensa... e le viene un'idea (stelline)"

        elif fa == "nasconde":
            p = self.punto(stanza, m.get("dietro", "dietro_divano"))
            A.append({"chi": chi, "va_a": p["x"], "punta_di_piedi": True, "velocita": 1.8, "emozione": "furbo", "muto": True})
            A.append({"chi": chi, "salta": True, "sale": p.get("sale", 230), "durata_salto": 0.8,
                      "guarda": "destra" if p["x"] < 0.5 else "sinistra"})
            A.append({"chi": chi, "pausa": 0.8, **R.camera("punto", x=p["x"], y=0.36, zoom=1.5, taglio=True, durata=1.0)})
            self.x[chi] = p["x"]
            self.su[chi] = p.get("sale", 230)
            dsc = f"{self.nome(chi)} si nasconde ({m.get('dietro', 'dietro il divano')})"

        elif fa == "sbuca":
            A.append({"chi": chi, "salta": True, "sale": 0, "durata_salto": 0.6, "emozione": "ride", "suono": "boing",
                      **R.camera("insieme", zoom=1.35, durata=2)})
            self.su[chi] = 0
            if m.get("spaventa"):
                v = m["spaventa"]
                A.append({"chi": v, "insieme": True, "ritardo": 0.3, "emozione": "paura", "salta": True, "suono": "stupore"})
            dsc = f"{self.nome(chi)} sbuca fuori" + (f" e spaventa {self.nome(m['spaventa'])}" if m.get("spaventa") else "")

        elif fa == "mostra":
            og = m["oggetto"]
            self.tipi.setdefault(og, m.get("tipo", og))
            a = {"chi": chi, "mostra": self.tipi[og], "id": og, "scala": m.get("scala", 0.7)}
            if m.get("su"):
                p = self.punto(stanza, m["su"])
                a.update({"x": p["x"], "y": p.get("y", 0)})
                self.oggetti[og] = {"stanza": stanza, "x": p["x"], "y": p.get("y", 0)}
            else:
                a["in_mano"] = True
                self.in_mano[chi] = og
            A.append(a)
            dsc = f"compare {self.tipi[og]}"

        elif fa == "regala":
            a_chi = m["a"]
            og = self.in_mano.get(chi)
            A.append({"chi": chi, "va_a": max(0.1, min(0.9, self.x.get(a_chi, 0.6) - 0.14)), "guarda": a_chi})
            A.append({"chi": a_chi, "emozione": "sorpreso", "guarda": chi, "pausa": 0.6,
                      **R.camera("vicino", su=a_chi, taglio=True, durata=1)})
            if og:
                A.append({"chi": a_chi, "prende": og, "pausa": 0.4})
                self.in_mano[a_chi] = og
                self.in_mano.pop(chi, None)
            A.append({"chi": a_chi, "emozione": "felice", "gesto": "evviva", "suono": "ding", "durata": 1.0,
                      **R.camera("insieme", durata=1.6)})
            A.append({"chi": chi, "effetto": "cuori", "pausa": 1.2})
            dsc = f"{self.nome(chi)} regala {self.tipi.get(og, 'una sorpresa')} a {self.nome(a_chi)}: cuori"

        elif fa in ("pace", "condivide"):
            con = m["con"]
            A.append({"chi": con, "guarda": chi, "emozione": "triste", "silenzio": 1.4,
                      **R.camera("vicino", su=con, taglio=True, durata=1.4)})
            A.append({"chi": chi, "emozione": "felice", "suono": "ding", "pausa": 0.8,
                      **R.camera("vicino", su=chi, taglio=True, durata=0.9)})
            A.append({"chi": con, "emozione": "felice", "gesto": "evviva", "durata": 0.9, **R.camera("insieme", durata=1.2)})
            A.append({"chi": chi, "effetto": "cuori", "pausa": 1.4})
            dsc = f"{self.nome(con)} è dispiaciuto, {self.nome(chi)} sorride: fanno pace (cuori)"

        elif fa == "ride":
            A.append({"chi": chi, "emozione": "ride", "suono": "risatina", "guarda": "camera", "pausa": 0.8,
                      **R.camera("insieme", durata=1.5)})
            for altro in m.get("con", []):
                A.append({"chi": altro, "insieme": True, "emozione": "ride", "guarda": "camera"})
            dsc = "ridono insieme"

        elif fa == "esce":
            A += self.esce(chi, stanza, m.get("verso", prossima), R, "corre" if m.get("di_corsa") else "cammina")
            dsc = f"{self.nome(chi)} esce verso {m.get('verso', prossima) or 'fuori'}"

        elif fa == "reagisce":
            a = {"chi": chi, "emozione": m.get("emozione", "sorpreso"), "pausa": m.get("pausa", 0.8)}
            for k in ("gesto", "suono", "guarda", "effetto"):
                if k in m:
                    a[k] = m[k]
            if "gesto" in a:
                a["durata"] = 1.2
            a.update(R.camera(m.get("camera", "vicino"), su=chi, taglio=True, durata=1.2))
            A.append(a)
            dsc = f"{self.nome(chi)}: {m.get('emozione', 'sorpreso')}"

        elif fa == "dorme":
            dsc = "si addormentano"  # gestito dalla scena (pose sedute)
            A.append({"chi": chi, "effetto": "zzz", "durata_effetto": 7,
                      **R.camera("panoramica", da=[0.3, 0.45, 1.45], a=[0.42, 0.5, 1.0], durata=7)})
            A.append({"pausa": 5.5})

        elif fa == "azioni":
            A += m["azioni"]
            for a in m["azioni"]:  # tiene lo stato in pari anche con le azioni scritte a mano
                c = a.get("chi")
                if c and "sale" in a:
                    self.su[c] = a["sale"]
                if c and "va_a" in a:
                    self.x[c] = a["va_a"]
            dsc = m.get("descrizione", "azioni scritte a mano")
        else:
            raise SystemExit(f"momento sconosciuto: {fa!r} (vedi LEGGIMI, sezione Scrittore di scene)")
        if m.get("suono") and A:
            A[-1]["suono"] = m["suono"]
        return A, dsc

    # -- una scena
    def scena(self, sc, prossima, indice):
        stanza = sc["stanza"]
        st = self.stanze[stanza]
        R = Regista()
        out = {k: copy.deepcopy(v) for k, v in st.items() if k not in ("nome", "porte", "punti", "musica")}
        out["camera"] = "auto"
        out["_nota"] = sc.get("nota", "")
        out["apertura"] = "sfuma" if sc.get("tempo_dopo") or indice == 0 else "taglio"
        out["chiusura"] = sc.get("chiusura", "taglio")
        out["musica"] = sc.get("musica") or self._musica(sc, st)
        # chi era già qui alla fine della scena prima resta in scena
        in_scena = {}
        for pid, ini in sc.get("in_scena", {}).items():
            in_scena[pid] = dict(ini)
            self.dove[pid] = stanza
            self.x[pid] = ini.get("x", 0.5)
            self.su[pid] = ini.get("y", 0)
        for pid, s in list(self.dove.items()):
            if s == stanza and pid not in in_scena and pid in self.x:
                ini = {"x": self.x[pid], "emozione": "furbo" if self.su.get(pid) else "felice"}
                if self.su.get(pid):
                    ini["y"] = self.su[pid]  # è ancora nascosto / salito sopra un mobile
                in_scena[pid] = ini
        if in_scena:
            out["in_scena"] = in_scena
        ogg = [{"tipo": self.tipi.get(i, i), "id": i, "x": o["x"], "y": o["y"], "scala": 0.5}
               for i, o in self.oggetti.items() if o["stanza"] == stanza]
        if ogg:
            out["oggetti"] = ogg
        azioni = []
        if indice == 0 or sc.get("apre_largo"):
            if st.get("prospettiva"):
                azioni.append({"pausa": 1.0, "camera": {"tipo": "panoramica", "da": [0.5, 0.4, 1.4], "a": [0.5, 0.55, 1.0]},
                               "durata_camera": 2.5})
            else:
                azioni.append({"pausa": 0.6, **R.camera("largo", durata=1.5)})
        righe = []
        for m in sc["momenti"]:
            A, d = self.momento(m, stanza, R, prossima)
            azioni += A
            righe.append(d)
        out["azioni"] = azioni
        self.storia.append((stanza, st.get("nome", stanza), sc.get("nota", ""), righe))
        return out

    @staticmethod
    def _musica(sc, st):
        fatti = {m["fa"] for m in sc["momenti"]}
        if "dorme" in fatti:
            return "nanna"
        if "insegue" in fatti or ("ruba" in fatti and "si_accorge" in fatti):
            return "avventura"
        if fatti & {"nasconde", "sbuca", "ruba"}:
            return "furbetta"
        return st.get("musica", "dolce")

    # -- episodio intero
    def episodio(self, trama):
        scene = trama["scene"]
        out_scene = []
        for i, sc in enumerate(scene):
            prossima = scene[i + 1]["stanza"] if i + 1 < len(scene) else None
            out_scene.append(self.scena(sc, prossima, i))
        titolo = trama["titolo"]
        slug = re.sub(r"[^a-z0-9]+", "-", titolo.lower()).strip("-")
        nomi = [self.nome(p) for p in self.casa["personaggi"]]
        ep = {
            "titolo": titolo, "serie": trama.get("serie", "Ginger in:"), "leggi_titolo": False,
            "uscita": f"episodi/{trama.get('codice', '')}{slug}", "musica": "dolce", "volume_musica": 0.32,
            "personaggi": copy.deepcopy(self.casa["personaggi"]),
            "sigla": copy.deepcopy(self.casa.get("sigla", {})),
            "scene": out_scene,
            "finale": copy.deepcopy(self.casa.get("finale", {})),
            "miniatura": {"scena": min(2, len(out_scene) - 1), "testo": trama.get("gancio", titolo), "forza": False},
            "titolo_youtube": f"{titolo} | {' & '.join(nomi)} | Cartoon for Kids",
            "descrizione": trama.get("logline", "") + "\n\nA cozy cartoon with no words, for kids of all ages.",
            "tag": ["cartoon for kids", "no words cartoon", "funny cartoon"] + [n.lower() for n in nomi],
            "_trama": trama,
        }
        return ep

    def storyboard(self, trama):
        r = [f"# {trama['titolo']}", "", f"_{trama.get('logline', '')}_", ""]
        for i, (stanza, nome, nota, righe) in enumerate(self.storia, 1):
            r.append(f"## Scena {i} — {nome}" + (f": {nota}" if nota else ""))
            r += [f"- {x}" for x in righe if x]
            r.append("")
        return "\n".join(r)

    def stato_finale(self):
        return {"dove": self.dove, "in_mano": self.in_mano, "oggetti": self.oggetti}


# ------------------------------------------------------------------------------------ ricette di storie
def _r_furto(P, A, ogg, rnd):
    return {
        "titolo": rnd.choice([f"The Missing {ogg.title()}", f"Who Took My {ogg.title()}?", f"{ogg.title()} Thief"]),
        "logline": f"{P.title()} has a lovely {ogg} all for herself... but sneaky {A.title()} has other plans!",
        "gancio": "Who took it?!",
        "oggetti": {"og": ogg},
        "scene": [
            {"stanza": "cucina", "nota": f"{P} finds the {ogg}", "momenti": [
                {"fa": "arriva", "chi": P.lower(), "con": "og", "tipo": ogg, "a": "bancone"},
                {"fa": "gusta", "chi": P.lower()},
                {"fa": "esce", "chi": P.lower(), "verso": "soggiorno"}]},
            {"stanza": "soggiorno", "nota": "the theft", "momenti": [
                {"fa": "arriva", "chi": P.lower(), "a": "centro"},
                {"fa": "posa", "chi": P.lower(), "su": "tazza"},
                {"fa": "va", "chi": P.lower(), "a": "camino"},
                {"fa": "arriva", "chi": A.lower(), "a": 0.7, "di_soppiatto": True},
                {"fa": "ruba", "chi": A.lower(), "oggetto": "og"},
                {"fa": "si_accorge", "chi": P.lower()},
                {"fa": "esce", "chi": P.lower(), "di_corsa": True}]},
            {"stanza": "cucina", "nota": "the chase", "momenti": [
                {"fa": "insegue", "chi": P.lower(), "dietro": A.lower(), "cade": True}]},
            {"stanza": "esterno", "nota": "lost in the snow", "momenti": [
                {"fa": "cerca", "chi": P.lower()},
                {"fa": "idea", "chi": P.lower()},
                {"fa": "esce", "chi": P.lower(), "verso": "cucina"}]},
            {"stanza": "soggiorno", "nota": "the trap and the peace", "momenti": [
                {"fa": "nasconde", "chi": P.lower()},
                {"fa": "arriva", "chi": A.lower(), "a": 0.64, "di_soppiatto": True},
                {"fa": "sbuca", "chi": P.lower(), "spaventa": A.lower()},
                {"fa": "condivide", "chi": P.lower(), "con": A.lower()},
                {"fa": "ride", "chi": P.lower(), "con": [A.lower()]}]},
        ]}


def _r_nascondino(P, A, ogg, rnd):
    stanze = ["cucina", "esterno"]  # la casa: soggiorno - cucina - giardino
    return {
        "titolo": rnd.choice(["Hide and Seek", "Where Is Snowy?", "Ready or Not!"]).replace("Snowy", A.title()),
        "logline": f"{A.title()} is the best at hide and seek... {P.title()} looks everywhere in the house!",
        "gancio": "Where is he?!",
        "scene": [
            {"stanza": "soggiorno", "nota": "let's play", "momenti": [
                {"fa": "arriva", "chi": P.lower(), "a": "centro"},
                {"fa": "arriva", "chi": A.lower(), "a": 0.7, "insieme": True, "ritardo": 0.5},
                {"fa": "reagisce", "chi": A.lower(), "emozione": "furbo", "gesto": "indica", "camera": "primo_piano"},
                {"fa": "reagisce", "chi": P.lower(), "emozione": "felice", "guarda": "camera", "gesto": "pensa"},
                {"fa": "esce", "chi": P.lower(), "verso": "cucina", "di_corsa": True},
                {"fa": "nasconde", "chi": A.lower()}]},
            {"stanza": stanze[0], "nota": "looking around", "momenti": [
                {"fa": "arriva", "chi": P.lower(), "a": "centro", "di_corsa": True},
                {"fa": "cerca", "chi": P.lower(), "emozione": "neutro"},
                {"fa": "esce", "chi": P.lower(), "di_corsa": True}]},
            {"stanza": stanze[1], "nota": "still nothing", "momenti": [
                {"fa": "arriva", "chi": P.lower(), "a": "centro", "di_corsa": True},
                {"fa": "cade", "chi": P.lower()},
                {"fa": "cerca", "chi": P.lower(), "emozione": "triste"},
                {"fa": "esce", "chi": P.lower()}]},
            {"stanza": "soggiorno", "nota": "found!", "tempo_dopo": True, "momenti": [
                {"fa": "arriva", "chi": P.lower(), "a": "centro", "emozione": "triste"},
                {"fa": "reagisce", "chi": P.lower(), "emozione": "triste", "gesto": "spallucce"},
                {"fa": "sbuca", "chi": A.lower(), "spaventa": P.lower()},
                {"fa": "ride", "chi": A.lower(), "con": [P.lower()]}]},
        ]}


def _r_regalo(P, A, ogg, rnd):
    ogg = ogg if ogg in ("regalo", "torta", "carota", "stella") else "regalo"
    return {
        "titolo": rnd.choice(["The Secret Surprise", "Don't Peek!", "A Gift for a Friend"]),
        "logline": f"{P.title()} hides a surprise for {A.title()}... but curious {A.title()} just can't wait!",
        "gancio": "Don't peek!",
        "scene": [
            {"stanza": "cucina", "nota": "the surprise", "momenti": [
                {"fa": "arriva", "chi": P.lower(), "a": "bancone"},
                {"fa": "mostra", "chi": P.lower(), "oggetto": "dono", "tipo": ogg},
                {"fa": "reagisce", "chi": P.lower(), "emozione": "felice", "guarda": "camera", "effetto": "cuori"},
                {"fa": "esce", "chi": P.lower(), "verso": "soggiorno", "di_soppiatto": True}]},
            {"stanza": "soggiorno", "nota": "hiding the gift", "momenti": [
                {"fa": "arriva", "chi": P.lower(), "a": "centro", "di_soppiatto": True},
                {"fa": "posa", "chi": P.lower(), "su": "tazza"},
                {"fa": "arriva", "chi": A.lower(), "a": 0.75, "di_corsa": True},
                {"fa": "reagisce", "chi": P.lower(), "emozione": "sorpreso", "suono": "stupore", "camera": "primo_piano"},
                {"fa": "reagisce", "chi": A.lower(), "emozione": "furbo", "camera": "primo_piano"},
                {"fa": "ruba", "chi": A.lower(), "oggetto": "dono", "scappa": True}]},
            {"stanza": "cucina", "nota": "give it back!", "momenti": [
                {"fa": "insegue", "chi": P.lower(), "dietro": A.lower(), "cade": rnd.random() < 0.6}]},
            {"stanza": "esterno", "nota": "it was for you", "momenti": [
                {"fa": "arriva", "chi": A.lower(), "a": 0.3, "di_corsa": True},
                {"fa": "arriva", "chi": P.lower(), "a": 0.6, "di_corsa": True, "insieme": True, "ritardo": 0.6},
                {"fa": "reagisce", "chi": P.lower(), "emozione": "felice", "gesto": "indica"},
                {"fa": "pace", "chi": P.lower(), "con": A.lower()},
                {"fa": "ride", "chi": A.lower(), "con": [P.lower()]}]},
        ]}


RICETTE = {
    "furto": ("Il furto: l'amico ruba l'oggetto, inseguimento per la casa, trappola, pace", _r_furto),
    "nascondino": ("Nascondino: l'amico si nasconde, la protagonista cerca in tutte le stanze", _r_nascondino),
    "regalo": ("Il regalo segreto: l'amico curioso lo ruba prima del tempo", _r_regalo),
}


def apertura_da_finale(ep_prec, P):
    """L'episodio nuovo comincia dove è finito quello vecchio: se dormivano, si svegliano."""
    ultima = ep_prec["scene"][-1]
    in_scena = ultima.get("in_scena", {})
    if not any(s.get("emozione") == "assonnato" for s in in_scena.values()):
        return None
    sveglia = [{"fa": "azioni", "descrizione": "si svegliano sul divano, si stiracchiano e saltano giù",
                "azioni": [{"pausa": 1.2, "camera": {"tipo": "panoramica", "da": [0.42, 0.5, 1.0], "a": [0.22, 0.42, 1.5]},
                            "durata_camera": 2.5}]}]
    for i, (pid, s) in enumerate(in_scena.items()):
        sveglia[0]["azioni"] += [
            {"chi": pid, "emozione": "felice", "guarda": "camera", "suono": "ding" if i == 0 else None, "pausa": 0.5},
            {"chi": pid, "posa": None, "salta": True, "sale": 0, "durata_salto": 0.7, "insieme": i > 0, "ritardo": 0.3 * i}]
    for a in sveglia[0]["azioni"]:
        for k in [k for k, v in a.items() if v is None and k != "posa"]:
            a.pop(k)
    ini = {pid: {k: v for k, v in s.items() if k in ("x", "y", "posa", "guarda")} | {"emozione": "assonnato"}
           for pid, s in in_scena.items()}
    return {"stanza": "soggiorno", "nota": "the morning after", "tempo_dopo": True, "in_scena": ini,
            "momenti": sveglia + [{"fa": "reagisce", "chi": P, "emozione": "felice", "guarda": "camera",
                                   "gesto": "saluta"}]}


# ----------------------------------------------------------------------------------------------- main
def trova_casa(cartella, nome=None):
    for c in ([Path(nome)] if nome else []) + [cartella / "casa" / "stanze.json"]:
        c = c if c.is_absolute() else (cartella / c)
        if c.exists():
            return c
    raise SystemExit("non trovo le stanze: passa --casa cartella/casa/stanze.json")


def scrivi(trama, cartella, casa_path, nome_file):
    casa = json.loads(casa_path.read_text())
    s = Scrittore(casa, casa_path.parent.relative_to(cartella) if casa_path.is_relative_to(cartella) else casa_path.parent)
    for k, v in trama.get("oggetti", {}).items():
        s.tipi[k] = v
    ep = s.episodio(trama)
    dest = cartella / nome_file
    dest.write_text(json.dumps(ep, indent=1, ensure_ascii=False))
    md = dest.with_suffix(".storyboard.md")
    md.write_text(s.storyboard(trama))
    print(f"✍️  scritto {dest}\n📋 storyboard {md}\n   {len(ep['scene'])} scene · prova: python3 cartoni/crea.py {dest} --anteprima")
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trama", nargs="?", help="trama a momenti (JSON)")
    ap.add_argument("--continua", help="episodio precedente (JSON): scrive il prossimo")
    ap.add_argument("--ricetta", choices=sorted(RICETTE))
    ap.add_argument("--oggetto", default=None, help="l'oggetto della storia (es. regalo, torta, carota)")
    ap.add_argument("--seme", type=int, default=None)
    ap.add_argument("--casa", default=None, help="stanze.json (default: <cartella>/casa/stanze.json)")
    ap.add_argument("--ricette", action="store_true")
    a = ap.parse_args()
    if a.ricette:
        for k, (d, _) in RICETTE.items():
            print(f"  {k:12s} {d}")
        return
    if a.trama:
        p = Path(a.trama).resolve()
        trama = json.loads(p.read_text())
        cartella = p.parent
        nome = p.name.replace("trama-", "").replace(".trama", "")
        scrivi(trama, cartella, trova_casa(cartella, a.casa), nome if nome != p.name else "episodio-" + p.name)
        return
    if a.continua:
        p = Path(a.continua).resolve()
        prec = json.loads(p.read_text())
        cartella = p.parent
        casa_path = trova_casa(cartella, a.casa)
        casa = json.loads(casa_path.read_text())
        pg = list(casa["personaggi"])
        P, A = pg[0], (pg[1] if len(pg) > 1 else pg[0])
        n = int(re.search(r"ep(\d+)", p.name).group(1)) + 1 if re.search(r"ep(\d+)", p.name) else 2
        rnd = random.Random(a.seme if a.seme is not None else n)
        usate = (prec.get("_trama") or {}).get("ricetta")
        scelte = [k for k in RICETTE if k != usate and k != "furto"] or list(RICETTE)
        ric = a.ricetta or rnd.choice(scelte)
        ogg = a.oggetto or rnd.choice(["regalo", "torta", "carota", "stella"])
        trama = RICETTE[ric][1](P, A, ogg, rnd)
        trama["ricetta"] = ric
        trama["codice"] = f"ep{n}-"
        trama["precedente"] = p.name
        ap_sc = apertura_da_finale(prec, P)
        if ap_sc:
            trama["scene"].insert(0, ap_sc)
        slug = re.sub(r"[^a-z0-9]+", "-", trama["titolo"].lower()).strip("-")
        (cartella / f"trama-ep{n}-{slug}.json").write_text(json.dumps(trama, indent=1, ensure_ascii=False))
        print(f"🧩 ricetta «{ric}», oggetto «{ogg}», continua da {p.name}")
        scrivi(trama, cartella, casa_path, f"ep{n}-{slug}.json")
        return
    ap.print_help()


if __name__ == "__main__":
    sys.exit(main())
