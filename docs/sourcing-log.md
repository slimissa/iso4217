# Sourcing log

How each count in the README's sourcing progress came about, session by session (2.0.0, sessions C1 to C12, R1 and R2).
Until 2.0.0 R1 this text was the README's "Sourcing progress" paragraph; owner decision D3 (2026-12-24) moved it here
word for word, and the README now carries counters generated from the registry (`tools/sourcing_progress.py`) and one
row per session. The counts below are those of 2.0.0 R1, when the paragraph moved; the README's table is the live
count. Each record's note quotes the texts behind its values.

## The paragraph as it stood in 2.0.0 R1

**Sourcing progress** (ADR 0018; one batch per session C): the last legal-tender day is sourced on 35 of the 129 withdrawn records (CUC and ANG; since 2.0.0 C1 the twelve currencies of the 2002 euro changeover: ATS, BEF, DEM, ESP, FIM, FRF, GRD, IEP, ITL, LUF, NLG, PTE; since 2.0.0 C2 the nine later euro adopters: SIT, CYP, MTL, SKK, EEK, LVL, LTL, HRK, BGN; since 2.0.0 C3 four of the ten 2005-2023 redenominations: TRL, MZM, ZMK, SLL; since 2.0.0 C4 AZM; since 2.0.0 C5 RUR, from the Bank of Russia's Annual Report 1998; since 2.0.0 C6 TMM, from ISO 4217 amendment 142, which quotes the issuer's transition rules; since 2.0.0 C10 UAK, LTT, LVR and PLZ, from the National Bank of Ukraine, Lietuvos bankas, Latvijas Banka's order No. 11 of 1993 and Poland's Ustawa of 7 July 1994; since 2.0.0 R1 ISJ, from Lög nr. 35/1979, 7. gr., read in full) and on none of the 6 `historical_non_iso` records; 90 of the 135 are null and unsourced, each with a `recheck_date` (2027-06-30 or 2028-06-30, by what blocks it: ADR 0018, amendment of 2026-12-24) (since 2.0.0 C6, GHP and ZWN are renamings, and since 2.0.0 C7 BRN and since 2.0.0 C12 MTP: no day, because their notes did not stop being legal tender, and the text that shows the renaming as `legal_tender_end_source`). Since 2.0.0 C4, 6 of the 135 are not applicable (`legal_tender_applicable` false: USS, XRE, XFU, ZAL, CHC, ESB, codes that were never notes or coins), so their day is null because there is none, and `legal_tender_end_source` is the text that shows what each code is; USS's 2014-03-28, the date ISO removed the code, left `legal_tender_end`. The minor unit is sourced on 14 of the 135. Each euro legacy currency's rate (21 records) is held to the Council Regulation that fixed it, and MCF, whose rate no document states, has none (since 2.0.0 C2). Since 2.0.0 C3 the text that fixes a rate is a field, `conversion_rate_source`: set on 61 of the 103 records with a rate (the 21 euro predecessors, CUC, ANG, TRL, MZM, ZMK, SLL of batch 3, since 2.0.0 C4 AZM, since 2.0.0 C5 RUR and VEB, and since 2.0.0 C6 GHP and ZWN, two renamings whose rate of 1 is sourced by the amendment that shows the code change, and MGF, from Loi n° 94-004, and since 2.0.0 C7 BRB, BRC, BRE, BRR, ARP, ARA, PEI, ARL and ARM, from the laws and central banks of Brazil, Argentina and Peru, and BRN, a renaming whose rate of 1 is sourced by the Banco Central do Brasil's Resolução 1.689, and since 2.0.0 C8 UYN and UYP (Uruguay's Decreto-Ley 14.316 and Decreto 636/992), BOP (Ley 901, the Banco Central de Bolivia's copy) and MXP and MXN_OLD (the Banco de México), and since 2.0.0 C10 GNS and GNE (the Banque Centrale de la République de Guinée's "Histoire de la monnaie Guinéenne"), replacements at 1, and UAK, LTT, LVR and PLZ (the National Bank of Ukraine, Lietuvos bankas, Latvijas Banka and Poland's Ustawa of 7 July 1994), and since 2.0.0 C11 HRD and MKN (the Narodna banka Hrvatske's decision in Narodne novine 37/1994 and the Narodna banka na Republika Makedonija's Annual Report 1993), and since 2.0.0 C12 ILP and ILR (the Bank of Israel), ISJ (Lög nr. 35/1979, 2. gr.) and MTP, a renaming whose rate of 1 is sourced by Malta's Act No. XIII of 1983, and since 2.0.0 R1 XEU, a replacement at 1, from Council Regulation (EC) No 1103/97); the other 42 keep a `recheck_date`. Since 2.0.0 C5, BEC, BEL, LUC, LUL, ESA and ESB have no successor and no rate: ISO withdrew them years before the euro, and no text read names what replaced them. Batch 3 (the ten 2005-2023 redenominations: ROL, TRL, AZM, MZM, GHC, ZMK, BYR, MRO, STD, SLL) sourced four days and four rates in C3 and AZM's in C4 (Presidential Decree No. 189 of 2005); the other five wait for a central bank or gazette text that could not be read (a second search in C4 found none for ROL, BYR, GHC, MRO or STD). In C4, SLL's day moved from its 2024 Act to the Bank of Sierra Leone's notice of 10 March 2023, and ZMK's day and rate from a mirror to the National Assembly's page for its Act; TRL and CUC keep their sources, the official copies (the Resmî Gazete, the Gaceta Oficial) being out of reach, and CUC's note says its source is a mirror. Of the sixteen candidates looked at in C4 as possibly never cash, six had a text that says so; the other ten (BEC, BEL, LUC, LUL, ESA, ADP, ECV, XEU, XFO, AYM) stay `true` until one is found. Batch C5 (the twelve 1998-2018 redenominations: AFA, BGL, SRG, RUR, MGF, GHP, SDD, VEB, VEF, TMM, YUM, CSD) sourced RUR's day and rate (the Bank of Russia's Annual Report 1998) and VEB's rate (the Banco Central de Venezuela) in C5; the other ten wait for a central bank or gazette text; GHP, which waited for an owner decision in C5 (ISO 4217 amendment 139 shows it was the new Ghana cedi's first code, renamed GHS, not the old cedi's), is a renaming since C6. Also in C5, STD's note quotes the two texts of its central bank that give two last days (29 or 30 June 2018), so its day stays null, and ESA's and ESB's notes say only what List Three and the Orden of 23 January 1981 say; CUC's day, from SIX amendment 178, waited for an owner decision on whether a SIX amendment may source a legal-tender day. In C6 (owner decision D1, ADR 0018 amended 2026-12-21) a SIX amendment sources a day only where it quotes the issuer's own text with that day: amendment 178 paraphrases, so CUC's 2021-06-30 now stands on Decreto-Ley 37/2021 (the Gaceta Oficial's own copy), and amendment 142 quotes the Central Bank of Turkmenistan's transition rules, so TMM has 2009-12-31; a note marks either case with a dated "Issuer's text, as SIX quotes it" or "as SIX hosts it" passage (SLL). Also in C6 (owner decision D2), `succession` records how a code ended: GHP and ZWN are renamings (a new code for the same currency: rate 1, no last day, the amendment that shows the change as the source), and the 30 records whose note quotes the text that fixes the ratio are replacements; YUM, CSD, MGF, RHD, ZWC and AOK stay null, no text read showing a renaming. ESA's and ESB's names are List Three's. Batch C6 (Zimbabwe and Angola: RHD, ZWC, ZWD, ZWN, ZWR, ZWL, AOK, AON, AOR) found no last day; it corrected three successors from ISO's amendments (ZWD to ZWR at 10,000,000,000, ZWN to ZWD, ZWL to ZWG at 2498.7242, none with a Reserve Bank text, so those rates keep a `recheck_date`) and sourced MGF's rate (Loi n° 94-004). RUR's decree and STD's ratio could not be read (pravo.gov.ru, kremlin.ru and bcstp.st did not answer). Batch C7 (Brazil, Argentina and Peru: BRB, BRC, BRN, BRE, BRR, ARP, ARA, ARY, PES, PEH, PEI, and in `historical_non_iso` ARL and ARM) found no last day: the texts read give a term, leave the dates to the central bank, say "until D" without saying whether D is the last day, or (the Banco Central de la República Argentina) list a date per note and coin without defining it. It sourced ten rates, made BRN a renaming of BRE (Lei 8.024 and Resolução 1.689: the cruzado novo notes carried on as cruzeiros), and nulled two successors that did not fit: ARY's (ARP had ended in 1985-07, before ARY's "1989 to 1990") and PEH's (the inti replaced one sol, and List Three's months point at PES). ARY's and PES's notes no longer call them alternative codes, a claim no source made; their `name` fields still do, pending an owner decision, as does PEI's minor unit (0, while the Banco Central de Reserva del Perú says the inti was divisible into 100 céntimos). Also in C7, CUC's note gives the article numbers of both decrees as each prints them: Decreto-Ley 37/2021 cites Artículo 3.2 of Decreto-Ley 17 (shops taking the peso convertible during the 180-day term), where the note cited only 2.2 and 2.3 (the term itself and its end). Session C8 applied four owner decisions: BRN's renaming stays, its later loss of legal tender being an end for the notes, not for BRN; ADR 0018's "replacement" now covers a new unit at a quoted ratio whether the old notes were exchanged or carried on (no record changed value; MGF meets the new wording and waits for a decision); PEI's minor unit is 2, from the Banco Central de Reserva del Perú's book; ARY and PES take List Three's names, "Peso" and "Sol". PES's successor is now named by the Banco Central de Reserva del Perú's 1985 Inti regulation, which cannot tell PES from PEH and gives no ratio. ECV stays legal tender applicable: no text of the issuer or the law that created the UVC was read. Batch C8 (Uruguay, Bolivia, Nicaragua, Mexico and Ecuador: UYN, UYP, BOP, NIC, MXP, ECS, and in `historical_non_iso` MXN_OLD) found no last day: the Uruguayan laws leave it to the central bank's exchange order, Bolivia's Ley 901 day was moved by later laws read only on unofficial copies, the Banco de México's day covers coins only, and no official text was read for Nicaragua's or Ecuador's. It sourced five rates and quoted the openings no text supports (UYP's day, which Decreto 636/992 contradicts; NIC's ratio and day; MXN_OLD's "reintroduced"; ECS's day). Session C9 applied four owner decisions: MGF's `succession` stays null, Loi n° 2003-004, which holds the 2005 change of unit, not having been read (the Assemblée nationale's copy did not answer); PES and PEH share one story, `replaced_by` PEI and an unsourced rate of 1000 on both, the 1985 Inti regulation naming no ISO code and no ratio, so C7's null for PEH is withdrawn; MXP and MXN_OLD share one story, `minor_units` and `symbol` null on both, no text read stating the old peso's minor unit or sign (the Banco de México's texts divide only the 1993 unit); GNS and UGW take List Three's names, "Syli" and "Old Shilling", the last two names that called a code an alternative. Batch C9 (Africa: ZRZ, ZRN, GWE, GWP, MZE, MLF, GQE, GNS, GNE, LSM, UGS, UGW) found no last day and no rate: the BEAC, the Banco de Moçambique, the Banque Centrale de la République de Guinée and the Bank of Uganda name what came next without a ratio; the BCEAO's texts on Mali and Guinea-Bissau did not answer or could not be read to the page; ZRN's 1998 Décret-loi was read only on a mirror. GNS and GNE, and UGS and UGW, two codes for one currency each, carry one story. The notes quote the openings no text supports. Session C10 ("a code is not a symbol") applied three owner decisions: GNS and GNE are replacements at 1 with a minor unit of 2, from the Banque Centrale de la République de Guinée's "Histoire de la monnaie Guinéenne" (the new franc replaced the syli "sur la base de 1 syli = 1 GNF", new notes exchanged from 2 to 28 January 1986; the syli "divisé en 100 cauris"), with no last day, the book giving none; MXP and MXN_OLD carry the sign "$", the Decreto of 22 June 1992 saying the unit "continuará representándose con el símbolo "$"" (their minor unit stays null); and of the 32 withdrawn and `historical_non_iso` records whose symbol was their own code, 29 are null and SIT, ROL and LVR keep it, their issuers writing amounts with it, so `format` prints the code where the symbol is null (a fixture group, `withdrawn_format`, holds the four wrappers to it). Batch C10 (the Soviet successor states and Poland: SUR, GEK, UAK, LTT, LVR, TJR, BYB, PLZ) sourced four last days and four rates, each a replacement: UAK (the National Bank of Ukraine, 16 September 1996, 100 000:1), LTT (Lietuvos bankas, 20 July 1993, 100:1), LVR (Latvijas Banka's order No. 11 of 1993, no longer a means of payment from 18 October 1993, so 17 October; 200:1) and PLZ (the Ustawa of 7 July 1994, legal tender until 31 December 1996, 10 000:1); GEK's and TJR's texts admit two readings, BYB's and SUR's were read only on mirrors, and SUR covers the whole USSR. Session C11 ("pin to what will still exist") pinned dtolnay/rust-toolchain to the head of its `master` branch, its `stable` branch having been force-moved off the commit pinned before (CONTRIBUTING.md, "Toolchain pins"), made every bundle's `apply.sh` check all its patches in a scratch worktree before touching the real tree (CONTRIBUTING.md, "Applying a patch bundle"), and nulled the symbols of LVR and ROL, which C10 had kept: in "1 LVL = 200 LVR" and "Symbol: RON (prev: ROL, …)" the issuers write ISO codes, not signs, and an ISO code written by an issuer is a code, not a sign; SIT alone keeps its code. Batch C11 (central and south-eastern Europe: ROK, BGJ, BGK, CSJ, CSK, DDM, HRD, BAD, YUD, YUN, YUR, MKN, ALK) sourced no last day and two rates, both replacements: HRD (the Narodna banka Hrvatske, Narodne novine 37/1994: 1 kuna worth 1000 dinars) and MKN (the Narodna banka na Republika Makedonija's Annual Report 1993: 100:1); DDM's, HRD's and MKN's texts give days with two readings, DDM's treaty gives two ratios, and for ROK, BGJ, BGK, CSJ, BAD and the three Yugoslav dinars no issuer or gazette text was found, so their unsourced rates stay with a `recheck_date` and their notes no longer open with claims no text states. Batch C12, the last legal-tender batch (Asia, the Middle East, Iceland, Malta, Monaco and Timor: LAJ, ILP, ILR, MTP, BUK, VNC, ISJ, MVQ, YDD, TPE, MCF), sourced no last day and four rates: ILP and ILR (the Bank of Israel: 10 pounds to the sheqel, 1,000 old sheqalim to the new sheqel) and ISJ (Lög nr. 35/1979: one new króna worth one hundred old ones, not 1:1), all three replacements, and MTP, a renaming (Malta's Act No. XIII of 1983: a change in the English name of the currency only, pound to lira). ISJ's last day (1981-06-30, if 7. gr. reads as its fragments suggest) waited for a full reading of the law, taken in 2.0.0 R1 (1981-06-30); LAJ, BUK, VNC, MVQ, YDD and MCF found no issuer or gazette text, and TPE's UNTAET regulation does not name the escudo. 9 of the 135 records have every source set and `recheck_date` null.

## 2.0.0 R1: release what is proven, date what is not

Session R1, the first of two release sessions, sourced one day and one rate, re-read the fragments the C sessions left,
covered the eleven codes no batch had, and applied three owner decisions of 2026-12-24.

- **ISJ's last day** is 1981-06-30: Lög um breytt verðgildi íslensks gjaldmiðils, nr. 35/1979, 7. gr., read in full from
  the text layer of Alþingi's Lagasafn PDF: "Frá og með 1. júlí 1981 skulu seðlar þeir og mynt, sem út var gefin fyrir
  1. janúar 1981, hætta að vera lögmætur gjaldmiðill í lögskiptum manna." The 18 months of redemption that follow are
  an end of exchange. C12 had held the day null, the enacted sentence having come back only in paraphrase.
- **The 18 fragment quotes** C12 listed were re-read. ISJ's three, read in full, lost their markers; DDM's Article 10(5)
  of the Vertrag, given by C11 in paraphrase, is quoted in its first sentence and the rest marked as paraphrase; the other
  ten records' quotes came back the same from a second reading but could not be read in full here, and each note says
  so in a dated "Reading (2.0.0 R1)" passage. The values they support (the rates of HRD, MKN, ILP and ILR; MTP's renaming)
  stand on the issuer's or the gazette's own document at its own URL. No value changed.
- **The eleven codes no batch covered** (BEC, BEL, LUC, LUL, ESA, SDP, ADP, ECV, XEU, XFO, AYM): XEU is a replacement at
  1, from Council Regulation (EC) No 1103/97, Article 2(1) ("at a rate of one euro to one ECU"); ADP's note no longer
  names Regulation 2866/98 as fixing its rate, which it does not; SDP's and ECV's openings, which no text states, are
  quoted as former text; AYM's List Three entry carries AZN's List One name, "Azerbaijan Manat", not AZM's. No text was
  found for a last day or for "never notes or coins" on any of the eleven.
- **Owner decision D1**: `recheck_date` follows what blocks the record, named in one note passage "Recheck (2.0.0 R1):
  <category>." (ADR 0018, amendment of 2026-12-24): of the 126 records with a recheck date, 17 are due 2027-06-30
  (retry-source or mirror-only) and 109 are due 2028-06-30 (two-readings or no-text-found only).
- **Owner decision D2**: of the 18 active and non_iso records whose symbol was their own code, 12 are null (the nine
  funds codes and units of account, VED, FRAX and TUSD) and 6 keep it, their issuer or project writing the code as the
  sign of amounts: CHF (the Swiss National Bank), XRP, SOL, BNB, ADA and USDP. `format` prints the code where the symbol
  is null; a fixture group, `active_non_iso_format`, holds the four wrappers to it.
- **Owner decision D3**: the README's counters are generated by `tools/sourcing_progress.py` and checked by
  `tools/check_readme_drift.py`; the README gives one row per session; this file holds the paragraph that was there.

## 2.0.0 R2: nothing ships that says it is unchecked

Session R2, the second release session, read in full the twelve documents the maintainer saved on 2026-12-25 for the
records R1 left on fragments, cleared the seven to-dos left in non_iso notes, and nulled one symbol. No last day and no
rate were sourced; no value of a withdrawn record changed.

- **USDP's symbol** is null: "1 USDP = 1 USD", the Paxos text R1 kept it on, is a conversion formula that writes two
  codes, the reason LVR and ROL went null in C11. Of the 18 active and non_iso records whose symbol was their own code,
  13 are null and 5 keep it (CHF, XRP, SOL, BNB, ADA).
- **The seven non_iso to-dos** (XRP, SOL, BNB, ADA, DOGE, FRAX, TUSD) are gone: `introduced` is quoted from each project's
  own page for SOL, ADA and DOGE (XRP's page gives June 2012, so its day 01 is the schema's placeholder); TUSD's entity is
  "TrueUSD", the name its own site prints; BNB's minor unit (18) is unsourced; each `market_cap_rank` is the v1.4.0
  snapshot, `tools/refresh_market_caps.py` not having been rerun (CoinGecko refuses the sandbox). `tools/validate.py`
  now fails on VERIFY, TODO, FIXME or TBD as a word in any note (`NOTE_HAS_TODO`).
- **Read in full**: HRD (Narodne novine 37/1994, items 665 and 682), MKN (the NBRM's Annual Report 1993), ILR (the Bank
  of Israel's first new-sheqel series), XEU (Regulation 1103/97), MTP (Act No. XIII of 1983, section 5(2) on the page
  images), ALK (the Bank of Albania's booklet, page 3), BAD (the CBBH's anniversary page), and DDM's Article 10 of the
  Staatsvertrag with the Bekanntmachung of 23 May 1991. Every quote stood; DDM's Article 10(5) is now quoted as printed
  where R1 had a paraphrase. HRD's and MKN's days keep two readings; DDM keeps both days, Anlage I, Article 1(4), the
  article that would decide, being unread; ALK's rate stays null, List Three's "Old Lek" (withdrawn 1989-12) not being
  shown to be the 1947 lek that the booklet divides by 10 in 1965.
- **Still fragments**: ILP's rate rests on the Bank of Israel's "The Israeli currency system", not on the "Sheqel Series"
  read here (which only implies the 10:1), so it stays on fragments; CSK, and Anlage I of the Staatsvertrag, too. TPE's
  regulation now answers 404 and is no longer a document to retry.
- **recheck_date**: 2027-06-30 on 11 records (17 before R2), 2028-06-30 on 115 (109); retry-source names 7 (13).

## 2.0.3 D1: a retry is evidence too

Session D1 re-checked the eleven records whose `recheck_date` was 2027-06-30 (retry-source and mirror-only), against
the documents the owner saved in Firefox on 2026-12-28 and the attempts that failed that day. Each file below is
identified by its SHA-256; a note quotes a file at most once per value it sources and never gives its URL (ADR 0005).

### The files

| File | SHA-256 | Document | URL | Pages read |
|---|---|---|---|---|
| b43 | `0e94d273462c5e7177452a9f2eb9c69f0d48bd877759d361b99a98031631c34b` | BCEAO, Rapport annuel 1997 (209 p.) | https://www.bceao.int/sites/default/files/2026-10/Rapport_annuel_de_la_BCEAO_1997.pdf | all, text layer; the 16 pages without text are photographs and blanks |
| b44 | `c41e601970e7b13d25eb61427aa570910d2ba282c09b9963c88f038e6d18b4a2` | BCEAO, Rapport d'activité 1984, year to 30 September 1984 (287 p.) | https://www.bceao.int/sites/default/files/2026-08/Rapport%20d_activit%C3%A9%20de%20la%20BCEAO_1984.pdf | all, text layer; the 33 pages without text are covers, photographs and charts |
| b56 | `046ae7163a0d00a1f43e55459819cd35ee18e75ee3105e5daa689afc13038f96` | BCEAO, Histoire de l'UMOA, Tome II (638 p.) | https://www.bceao.int/sites/default/files/inline-files/TOME-II_Histoire_de_l-UMOA.pdf | pp. 535 to 566, text layer and page images; the printed page numbers are the PDF's |
| b51 | `34f3ad46e838081bd570894e5ee7428a35238e6191fe069565c48b91ce4f60e8` | Deutscher Bundestag, Drucksache 11/7171 of 18 May 1990 (144 p.) | https://dserver.bundestag.de/btd/11/071/1107171.pdf | all, text layer; Anlage I from p. 70 |
| b53 | `aaddf1027e824e1a9b22aa6a24f56033b2b29a16769c8a05eed34f7b10adb154` | Congreso Nacional del Ecuador, Secretaría General, Ley para la Transformación Económica del Ecuador, "Libro auténtico de legislación ecuatoriana" (54 p., scanned; ILO Natlex) | https://natlex.ilo.org/dyn/natlex2/r/natlex/fe/details?p3_isn=56066 | all 54 page images (no text layer); Artículo 1 on page 2, the eleventh transitional provision on page 48, the final provision and the certificate on page 50 |
| b45 | `d6bb1f7a1bf04079d911529e21448ce2df2f5b762396539be81c58645d111d05` | Česká národní banka, "Malé výročí velké události" (Bankovnictví, 22 February 2008), 4 p. | https://www.cnb.cz/cs/verejnost/servis-pro-media/autorske-clanky-rozhovory-s-predstaviteli-cnb/Male-vyroci-velke-udalosti-00001 | all, text layer |
| b46 | `cb021a2870b68c1d369a87e28440cba23e944cb57278d1b420fcba2ea123fcdd` | Parliament's index page for Zákon č. 60/1993 Sb. (title, Částka, date of effect) | https://psp.cz/sqw/sbirka.sqw?cz=60&r=1993 | all; not the law's text |
| b57 | `a0dc2b51518a2b9d13e3a1ce838c23a120f5ce33d7a256be11e0a57baad769b2` | Parliament's index page for vyhláška 62/1993 Sb. | https://psp.cz/sqw/sbirka.sqw?cz=62&r=1993 | all; not the decree's text |
| b58 | `51311cd2f43ad5c2be056e081e2376485db69bbee3cfec5aeed6c931e77c73fc` | Parliament's index page for vyhláška 112/1993 Sb. (effect from 1 May 1993) | https://psp.cz/sqw/sbirka.sqw?cz=112&r=1993 | all; not the decree's text |
| b59 | `a3dcd4115068212cdc376a36a2cf886a82f90290062b4c49e28132100185f24b` | Parliament's index page for vyhláška 158/1993 Sb. (effect from 1 June 1993) | https://psp.cz/sqw/sbirka.sqw?cz=158&r=1993 | all; not the decree's text |
| b60 | `e5325cb5bdc6ffe23ffc20f9b4d0a76910bec1f339c3a3c580eb03eb7ae852eb` | Parliament's index page for vyhláška 159/1993 Sb. (effect from 1 July 1993) | https://psp.cz/sqw/sbirka.sqw?cz=159&r=1993 | all; not the decree's text |
| b54 | `637c8752ad9752cda452de6d22540deaea6d4f2b1fe4c567e4ea123266cc2078` | Bank of Israel, "The Israeli currency system" (5 p.) | https://boi.org.il/en/economic-roles/coins/currency-system/ | all, text layer |
| b55 | `a4d89c7c0c5cc042146bc19b197beb8e4f3a179484a8135db6ddee2ba5b7e1ca` | SIX, ISO 4217 Amendment 170 (1 October 2021), 1 p. | not given in the session's brief: the owner's own file | all, text layer |

### The records

- **MLF's last day** is 1984-05-31: the BCEAO's communiqué, reproduced in b56 p. 551, demonetises the Mali franc
  "pour compter du 1er juin 1984", the first day without; b56 p. 535 defines demonetisation as the end of legal tender.
  The exchange to 31 August 1984 is an end of exchange (b44 PDF p. 163, printed p. 164, says it closed that day). Its
  rate, 2 Mali francs to 1 franc CFA, is sourced from the same communiqué; succession is "replacement".
- **GWP**: b43 (the accession effective 2 May 1997, the peso's conversion) and b56 pp. 554 to 564 (the exchange from
  2 May to 31 July 1997) name no last day of legal tender; the day stays null and the record is now no-text-found
  only. Its rate, 65 pesos to 1 franc CFA, is sourced from b56 p. 559; succession is "replacement".
- **DDM** keeps two readings and a null day. b51, the bill that approved the Staatsvertrag, prints the treaty as signed:
  Anlage I, Article 1(2) makes the Deutsche Mark the sole legal tender from 1 July 1990, and Article 1(4) keeps the GDR's
  1 to 50 Pfennig coins legal tender until federal coins replace them. b51 is the Bundestag's print, not the
  Bundesgesetzblatt, so it is not the enacted text under ADR 0018; the gazette's BGBl. 1990 II S. 537 was attempted on
  2026-12-28 through the bgbl.de archive viewer, which saved only the empty frame. retry-source stays; the record is
  due 2027-12-31.
- **ECS's rate** is sourced: b53, the Congreso Nacional's certified copy of the Ley para la Transformación Económica del
  Ecuador (the copy Natlex holds), Artículo 1, page 2: the Banco Central exchanges the sucres "a una relación fija e
  inalterable de veinticinco mil sucres por cada dólar"; succession is "replacement". The law's 180 days of exchange
  (page 48) are an exchange window; it names no last day of legal tender, so the day stays null and the record is
  no-text-found only (it was mirror-only: only a publisher's copy had been read).
- **CSK**: b45 read in full; its sentence on 1993 stands as quoted, a year and no day. b46 and b57 to b60 are the
  Parliament's index pages (titles, Částka, dates of effect), not the decrees. The texts were attempted on 2026-12-28
  and failed: http://aplikace.mvcr.cz/sbirka-zakonu/ViewFile.aspx?type=c&id=2662, id=2674 and id=2685 (the Sbírka
  scans of 62/1993, 112/1993, and 158 and 159/1993) and https://e-sbirka.cz/sb/1993/62, /112, /158 and /159, all
  "connection reset". retry-source stays; due 2027-12-31.
- **ILP**: b54 read in full; its "One Sheqel (IS) = 10 Israeli pounds" stands as printed, so the rate no longer rests
  on fragments, and the page gives no last day of the pound. The record is now no-text-found only; due 2028-06-30.
- **BOP**: on 2026-12-28 http://www.gacetaoficialdebolivia.gob.bo/normas/verGratis/8562 (Decreto Supremo 22400)
  answered 404, and http://www.vicepresidencia.gob.bo/ (Ley 956, id_busca=956) gave "host not found". No new value;
  due 2027-12-31.
- **MGF**: on 2026-12-28 the Assemblée nationale's copy of Loi n° 2003-004
  (https://www.assemblee-nationale.mg/wp-content/uploads/2020/11/, "Loi-n°-2003-004-...pdf") answered 403 Forbidden.
  No new value; due 2027-12-31.
- **BYB, SUR, ZRN**: the search of 2026-12-28 found no official online copy. BYB's Bank of Russia letter
  29-5-10/534 (28 February 2000) is only on mirrors; SUR's telegram 131-93 is only on consultant.ru and covers the
  Russian Federation only; ZRN's Décret-loi of 17 June 1998 (JO numéro spécial, 30 June 1998, pp. 7 to 11) is only on
  droitcongolais.info. Each stays mirror-only; due 2027-12-31.
- The sandbox could not reach any of the hosts that failed for the owner (bgbl.de, e-sbirka.cz, aplikace.mvcr.cz,
  gacetaoficialdebolivia.gob.bo, assemblee-nationale.mg), so none was retried from here.
- **VED's classification** stays "indexation". b55 says VED/926 is introduced "for any internal needs during the
  redenomination process, but is not replacing VES as the official currency code", and that the Banco Central de
  Venezuela will not adopt it. Against ADR 0003's written definitions: not circulating (owner decision D3, and the
  central bank does not adopt it), not fund (List One's IsFund is false for VED), not settlement (the amendment says
  nothing of settlement); "indexation" is the class ADR 0003 wrote for VED, a separate unit for the rebased bolívar,
  which is what the amendment describes. No value changed, so no consumer has to be told of this one.

### The totals

- **Values**: one last day sourced (MLF; 36 sourced days in all, 35 before), three rates (GWP, MLF, ECS; 64 sourced rates, 61 before); no
  value was removed. The 2.0.0 passages on these records stay as the record of what those sessions could read; each
  record now ends with its "Recheck (2.0.3 D1):" passage.
- **recheck_date**: none due 2027-06-30 (11 before D1); 7 due 2027-12-31 under the ADR 0018 amendment of 2026-12-28
  (CSK, DDM, BOP, MGF retry-source; BYB, SUR, ZRN mirror-only); 119 due 2028-06-30 (115). GWP, MLF, ECS and ILP left
  retry-source or mirror-only on evidence: each official text was read in full and names no day.
- **Not a data change**: the Python wrapper's dev extra (owner decision D4) now matches CI's pytest floor; the proof of
  its pytest-cov floor is in the comment in `wrappers/python/setup.py`.
- **Consumers**: of the fields that iso3166, corporate-actions, fin-conventions and settlement-calendar read
  (`tools/consumers.json`), none changed value in D1, which changed only `note`, `legal_tender_end`,
  `conversion_rate_source`, `succession` and `recheck_date` on withdrawn records. `meta.version` and `meta.updated`
  (read by iso3166, and `meta.version` by corporate-actions) move when 2.0.3 is released, as in every release.
  asset-identifiers is not in `tools/consumers.json`.
