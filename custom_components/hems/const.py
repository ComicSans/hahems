"""Konstanten für die HEMS-Integration."""

DOMAIN = "hems"

# Schema-Version der Optionen. Eine Quelle für beide Seiten: Der Config-Flow
# legt neue Einträge damit an, die Migration hebt alte darauf. Liefen sie
# auseinander, migrierte HEMS entweder endlos oder gar nicht.
#   2: schaltbare Lasten kennen `heat_coupled`
#   3: Heizkreis und Wärmepumpen-Analyse entfallen
#   4: Rolle Heizung; `heat_coupled` wird zu ihr migriert
SCHEMA_VERSION = 4

CONF_METER = "meter_entity"
CONF_PV_POWER = "pv_power_entity"
CONF_INVERT = "invert_meter"
# Manche Wechselrichter melden die PV-Leistung mit umgekehrtem Vorzeichen
# (negativ = Erzeugung). Ist die Option aktiv, dreht der Coordinator das
# Vorzeichen der gemessenen PV-Momentanleistung vor allen Weiterberechnungen.
CONF_INVERT_PV = "invert_pv_power"
# Manche Anlagen messen PV und Akku am selben Punkt (Hybrid-Wechselrichter):
# der PV-Sensor enthält dann die Akkuleistung — Entladen treibt den PV-Wert
# hoch, Laden senkt ihn. Ist die Option aktiv, rechnet der Coordinator die
# Akkuleistung aus der gemessenen PV heraus (pv - batterie_w), damit die
# Anzeige die reine Erzeugung zeigt.
CONF_PV_MINUS_BATTERY = "pv_minus_battery"
# Der Hausakku lädt die Wallbox grundsätzlich nicht (docs/produkt/CONCEPT.md, "Modulierbare
# Lasten weichen vor dem Speicher") — Entladen für ein Fahrzeug wäre eine
# Mitkopplung mit der Überschussregelung. Dieser Schalter hebt genau diese
# Sperre auf; Default False lässt bestehende Installationen unverändert.
CONF_BATTERY_TO_EV = "battery_to_ev"
CONF_BASELINE_W = "baseline_load_w"
CONF_NIGHT_W = "night_load_w"
CONF_DEVICES = "devices"
CONF_PRIORITY_MODE = "priority_mode"
CONF_WEATHER = "weather_entity"
CONF_FREE_KWH = "free_capacity_kwh"
CONF_FREE_H = "free_capacity_h"

PRIORITY_AUTO = "auto"
PRIORITY_BATTERY_FIRST = "battery_first"
PRIORITY_EV_FIRST = "ev_first"

# Optimierungsziel der Speicher-/Saldo-Regelung (Laufzeit-Select, orthogonal
# zum priority_mode, der nur die Überschussreihenfolge bestimmt).
#   eigenverbrauch  – bisheriges Verhalten: Bezug minimieren, Einspeisung
#                     ausdrücklich erlaubt (Regel-Residuum leicht in den Export),
#                     Ladeziel nur bis Nachtdeckung.
#   nulleinspeisung – echter Zero-Export: Regel-Residuum in den (minimalen)
#                     Bezug geschoben und Akku voll geladen, damit möglichst
#                     nichts ins Netz zurückfließt.
#   vollladen       – Ladeziel dauerhaft auf 100 %, sonst wie eigenverbrauch.
GOAL_SELF_CONSUMPTION = "eigenverbrauch"
GOAL_ZERO_FEEDIN = "nulleinspeisung"
GOAL_FULL_CHARGE = "vollladen"
GOALS = (GOAL_SELF_CONSUMPTION, GOAL_ZERO_FEEDIN, GOAL_FULL_CHARGE)

ROLE_FORECAST = "forecast"
ROLE_STORAGE = "storage"
ROLE_THERMAL = "thermal"
ROLE_SWITCHABLE = "switchable_load"
ROLE_MODULATED = "modulated_load"
ROLE_HEATING = "heating"

MODE_OBSERVE = "beobachten"  # empfehlen + loggen, nicht schalten
MODE_AUTO = "auto"  # empfehlen + schalten (Actuator aktiv)
# Nur noch diese beiden Modi (Tobias 12.10.2026, T-003): „invers-auto" und
# „aus" sind entfallen. Ein gespeicherter alter Wert wird beim Start nicht
# wiederhergestellt, der Modus fällt dann auf „beobachten" zurück (siehe
# `HemsModeSelect.async_added_to_hass`) — bewusst nicht auf „auto": wer
# invers-auto nutzte, hat vertauscht beschriftete Richtungsoptionen, und
# „auto" stellte den Speicher dort verkehrt herum.
# Die Modi, in denen der Actuator schreibt. Geprüft wird gegen diese Liste,
# nicht direkt gegen MODE_AUTO, damit Schalten und Verlassen (Akku freigeben,
# siehe `Actuator.release_battery`) an einer Stelle hängen.
MODES_ACTUATING = (MODE_AUTO,)

DEFAULT_BASELINE_W = 500
DEFAULT_NIGHT_W = 400
DEFAULT_RESERVE_SOC = 10
DEFAULT_MAX_CHARGE_W = 1200
DEFAULT_MAX_DISCHARGE_W = 1200
DEFAULT_BASE_TARGET = 48
DEFAULT_COMFORT_TARGET = 60
DEFAULT_FREE_KWH = 3.0
DEFAULT_FREE_H = 1.0

# Warmwasser: Legionellenschutz (wöchentliches Fenster mit erhöhtem Sollwert)
# und PV-Boost-Kriterien. Der Boost auf den Komfort-Sollwert wird nur
# empfohlen, wenn der Speicher fast voll ist UND kräftig eingespeist wird;
# beide Schwellen mit Hysterese (Ein-/Aus-Niveau), damit die Empfehlung
# nicht im Minutentakt kippt.
DEFAULT_LEGIONELLA_TARGET = 60
DEFAULT_BOOST_SOC_ON = 80  # Speicher-SoC (%), ab dem der Boost starten darf
DEFAULT_BOOST_SOC_OFF = 75  # ... und unter dem er wieder endet
DEFAULT_BOOST_SALDO_ON_W = -2800  # Netzsaldo, ab dem der Boost starten darf
DEFAULT_BOOST_SALDO_OFF_W = 200  # ... und ab dem er wieder endet
# Mindestabstand zwischen zwei Boost-Wechseln. Die Hysterese oben bremst den
# Boost gegen Messrauschen, nicht gegen die eigene Wirkung: Der Boiler zieht die
# Einspeisung selbst weg, die ihn eingeschaltet hat, und am Abend kommt sie
# nicht wieder. Am 04.08.2026 lief der Boost deshalb genau zwölf Minuten
# (18:14 an, 18:26 aus) — ein Sollwertsprung 48 → 60 → 48, den die Anlage als
# Takten sieht. Der Abstand gilt in beide Richtungen; nur den Rückweg zu
# bremsen, hieße bloß, das Takten um eine halbe Periode zu verschieben.
DEFAULT_BOOST_MIN_HOLD_MIN = 60

# Saldo-Regelung der Speicher: Proportionalregler auf den Netzsaldo mit
# Prioritaet "Bezug minimieren". Asymmetrische Gains (schnell gegen teuren
# Bezug, gemächlich beim Laden), Sollwert leicht in die Einspeisung
# verschoben, damit das Regel-Residuum nie im Bezug landet. Selbst-
# korrigierend über die gemessene Speicherleistung.
CONTROL_GAIN_DISCHARGE = 0.65
CONTROL_GAIN_CHARGE = 0.5
# Regel-Aggressivität (Laufzeit, per Select): skaliert beide Gains gemeinsam,
# damit der Regler Ladelücken schneller schließt. Wirkt NUR auf die
# Korrektur-Schrittweite pro Zyklus — der 60-s-Takt (und damit die maximale
# Umschaltrate von 1×/min) bleibt unberührt. Ein größerer Faktor gleicht
# schneller aus, erhöht aber die Oszillations-Amplitude; das 1.0-Cap in
# _storage_control verhindert Overshoot über die volle Ein-Schritt-Korrektur
# hinaus. „normal" = 1.0 = bisheriges Verhalten. Default „max" (aggressiv).
GAIN_MIN = "min"
GAIN_NORMAL = "normal"
GAIN_MAX = "max"
GAIN_LEVELS = (GAIN_MIN, GAIN_NORMAL, GAIN_MAX)
CONTROL_GAIN_FACTORS = {GAIN_MIN: 0.6, GAIN_NORMAL: 1.0, GAIN_MAX: 1.5}
DEFAULT_GAIN_LEVEL = GAIN_MAX
CONTROL_TARGET_OFFSET_W = 25.0
CONTROL_DEADBAND_W = 30.0
CONTROL_MIN_SETPOINT_W = 60.0  # kleinere Sollwerte werden auf 0 gerundet
# Ziel "Nulleinspeisung": der Regler hält das Netz auf einem kleinen Bezug
# statt auf leichter Einspeisung. Der Betrag liegt bewusst deutlich über
# Totband und Min-Sollwert (30/60 W) — sonst wäre das Ziel vom Eigenverbrauch
# (Offset 25 W) nicht unterscheidbar, weil die 50-W-Differenz weggerundet würde.
# Wirkung: gegen realen Export wird geladen, kleiner Restbezug (bis ~Offset)
# wird toleriert statt in die Einspeisung ausgeregelt; am Nullpunkt bleibt der
# Regler stehen (kein Zwangsbezug zum Laden).
CONTROL_ZERO_FEEDIN_OFFSET_W = 100.0

# Sofort-Refresh außerhalb des 60-s-Takts, wenn der Netzsaldo sprunghaft
# springt (PV-Wolkenkante, Lastsprung). Der reguläre Poll reagiert im
# schlechtesten Fall erst fast 60 s später auf so einen Sprung — der Speicher
# hängt bis dahin am alten Sollwert (Aktuierungs-Totzeit). Der Cooldown
# verhindert Update-Stürme bei einer Serie kleiner Sprünge (z. B. flackernde
# Wolkenkante); er ist bewusst kürzer als der reguläre Takt, sonst brächte
# der Sofort-Refresh keinen Zeitgewinn.
SALDO_JUMP_W = 800.0
SALDO_JUMP_COOLDOWN_S = 20.0

# Mindesthaltezeit der Speicher-Richtung (Tobias 12.10.2026, T-012): Nach einem
# Wechsel laden ⇄ entladen bleibt die Richtung mindestens so lange stehen;
# eine Gegenforderung in der Zeit pausiert den Speicher (0 W, Select bleibt).
# Jeder Wechsel kostet am Zendure rund 70 s Anlauf mit vollem Netzbezug bzw.
# Einspeisung, bei Wolkenkanten mehrfach je Viertelstunde. Ausnahme: ein
# Regelfehler ab SALDO_JUMP_W (großer Lastsprung) wechselt sofort.
STORAGE_DIRECTION_HOLD_S = 180.0

# Kaltreserve: als Reserve markierte Speicher nehmen am Entladen erst teil,
# wenn die übrigen im Mittel nur noch ON Prozentpunkte über ihrer eigenen
# Reserve-SoC stehen, und scheiden erst ab OFF Punkten wieder aus (Hysterese)
# — „erst kurz vor leer" (Tobias 12.10.2026, T-011; vorher fest 40/45 %
# mittlerer SoC, dann führte und leerte die Reserve zu früh). Sie trägt auch
# dann nur den Rest, nie die Führung. Das ist die Energie-Seite der Reserve,
# die Leistungs-Seite steht bei RESERVE_POWER_ON/OFF. Geladen werden sie
# zuerst und bis 100 %, unabhängig vom Ladedeckel: ein Notfallakku muss
# bereitstehen (Tobias 12.10.2026, T-002).
RESERVE_SOC_ON = 5.0
RESERVE_SOC_OFF = 10.0

# Speicher-Auswahl-Hysterese ("erst einen Akku nutzen, dann den nächsten").
# Die Zuteilung bündelt greedy auf den Speicher mit der meisten verfügbaren
# Energie. Bei fast gleichem Stand rotiert die Führung sonst jeden Zyklus, weil
# der arbeitende Speicher minimal unter die anderen fällt — jede Umschaltung
# ist eine kurze Leistungslücke (Netz-Spike) und ein Schaltvorgang, der die
# Akku-Elektronik verschleißt. Nach der Zendure-Verteilstrategie (Tobias
# 12.10.2026, T-002) wird die verfügbare Energie dafür in Stufen von
# LEAD_STEP_KWH gerechnet: Innerhalb derselben Stufe behält der FÜHRENDE
# Speicher den Vorrang, abgelöst wird er erst, wenn ein anderer eine ganze
# Stufe mehr hat. Bei 8 kWh ist das ein Wechsel je ~6 % Entladung (vorher ein
# SoC-Vorsprung von 12 %). Die Stufe verschiebt NUR die Reihenfolge, nie die
# Teilnahme-Schranke (Reserve-Grenze, Kaltreserve-Ausschluss bleiben
# unberührt). LEAD_POWER_W ist die |Leistung|, ab der ein Speicher als
# "arbeitend" gilt (über dem Mess-/Standby-Rauschen, unter dem kleinsten
# Setpoint von 60 W).
CONTROL_LEAD_STEP_KWH = 0.5
CONTROL_LEAD_POWER_W = 30.0
# Anteil an der Gesamt-Entladeleistung, ab dem ein Speicher als FÜHRUNG gilt
# und damit innerhalb seiner Energiestufe den Vorrang behält. Die absolute Schwelle LEAD_POWER_W
# allein reicht nicht: Muss die Zuteilung splitten (Soll über dem
# Einzelmaximum), steht der Mitläufer bei 70–120 W und liegt damit ebenfalls
# über 30 W. Dann gelten BEIDE als Führung, der Vorrang hebt sich auf, und die
# Rangfolge fällt auf den rohen SoC zurück — die Führung kippt bei jedem
# 1-%-Crossover. Am 07.09.2026 an drei Hyper 2000 gemessen: drei Wechsel in
# fünf Minuten, je rund 70 s voller Netzbezug (~1100 W), weil die abgelöste
# Einheit sofort gekappt wird und die neue erst einen Zyklus später steht.
# Ein Anteil über 0.5 kann nur EINEM Speicher zufallen — damit ist der Vorrang
# eindeutig und die Hysterese wirkt wieder so, wie sie beschrieben ist.
CONTROL_LEAD_SHARE = 0.5

# Entladen parallel statt greedy, sobald ein einzelner Speicher an seine
# Auslastungsgrenze käme. Zendure-Verteilstrategie (Tobias 12.10.2026, T-002):
# ein Gerät möglichst unter 85 % seiner Höchstleistung halten, vor allem wegen
# der Wärme — darüber läuft der nächste mit. Anteilig aufgeteilt bleiben die
# SoCs zudem gekoppelt, es entsteht kein Crossover und damit kein Wechsel.
#
# Schmitt-Trigger auf `soll / größtes Einzelmaximum`, damit die Betriebsart an
# der Grenze nicht flattert: parallel ab 85 %, zurück auf einen Akku unter 70 %.
CONTROL_PARALLEL_ON = 0.85
CONTROL_PARALLEL_OFF = 0.70

# Mindestleistung je Speicher, wenn auf mehrere verteilt wird. Unterhalb davon
# arbeitet der Wandler im ineffizienten Teillastbereich; dann trägt lieber ein
# Speicher allein (sofern er das Soll aufnehmen kann). Bewusst getrennt von
# CONTROL_MIN_SETPOINT_W: das ist die Rundungsgrenze für jeden Sollwert, auch
# den eines einzelnen Speichers — die anzuheben ließe kleine Überschüsse ins
# Netz laufen.
CONTROL_SPLIT_MIN_W = 150.0

# Kaltreserve als LEISTUNGSreserve (Tobias 12.10.2026, T-002): Der Reserve-
# Speicher springt auch ein, wenn die übrigen Speicher zusammen an ihre
# Auslastungsgrenze kämen — Schmitt-Trigger auf `soll / Σ Höchstleistung der
# übrigen`, gleiche 85-%-Grenze wie bei CONTROL_PARALLEL_ON.
RESERVE_POWER_ON = 0.85
RESERVE_POWER_OFF = 0.70

# Wie viele Minuten die SoC-Entität eines Speichers geschwiegen haben muss,
# damit er abgemeldet werden DARF. Gemessen wird `last_reported`, nicht
# `last_changed`. `unavailable`/`unknown` erkennt der Coordinator ohnehin; hier
# geht es um den Fall, den er NICHT erkennt: eine Entität, die ihren letzten
# Wert einfach stehen lässt.
#
# Schweigen allein meldet niemanden ab — das entscheidet `_stumm` im
# Coordinator, und es verlangt zusätzlich einen ENTLADE-Befehl, den der
# Speicher nachweislich nicht ausgeführt hat (nur diese Richtung ist ein
# Ausfallbeweis, seit 07.09.2026, siehe
# Aufgabe „Speicher-Selbstsperre", Git 129880c). Grund ist der 17.08.2026: Eine
# push-basierte Integration schreibt den Zustand nur bei Wertänderung, ein
# ruhender voller Akku ändert nichts — und wurde so ohne jeden Ausfall
# abgemeldet, was die Regelung in eine sich selbst haltende Sperre führte.
#
# Anlass ist der 15.08.2026: Ein Hyper 2000 fiel um 12:54 aus, seine
# SoC-Entität blieb auf 100 % stehen, und die greedy bündelnde Zuteilung gab
# genau diesem Speicher fünfeinhalb Stunden lang die volle Anforderung — er
# hatte ja rechnerisch die meiste Energie. Die beiden lebenden Speicher standen
# derweil auf 0 W, das Haus zog 1,1 kW aus dem Netz.
#
# 15 Minuten: weit über dem Meldetakt eines gesunden Speichers (Sekunden bis
# wenige Minuten), damit eine Netzlücke oder ein Integrations-Neustart keinen
# Speicher aus der Regelung wirft, und weit unter der Zeit, in der ein
# stummer Speicher nennenswert Energie kostet.
STORAGE_STALE_MIN = 15.0

# Physisches Ladeende (SoC-%), nicht der dynamische Lade-Deckel: Ein Zendure
# Hyper 2000 meldet 100 % faktisch nie (siehe Befund 07.09.2026,
# Aufgabe „Speicher-Selbstsperre", Git 129880c — L1/L3 standen bei 99 % im
# CV-Taper, `soc_limit = 1` vom Gerät selbst). Bewusst NICHT `plan.lade_deckel_soc`:
# Bei einem Deckel von 80 % und Ist-SoC 79 ist der Akku nicht im Taper, und
# eine Schwelle gegen den Deckel würde dort einen echten Ausfall als „fertig"
# maskieren — das war der Fehler von `ladeauftrag_in_frist_erfuellbar`
# (bis 07.09.2026, siehe Git-Historie), der außerdem gegen `lade_deckel_soc`
# statt gegen das physische Ladeende rechnete.
SPEICHER_VOLL_SOC = 99.0

# Akku-Ladestrategie über den Tag. Für die kalendarische Alterung zählt nicht
# der Spitzen-SoC, sondern die ZEIT bei hohem SoC. Der Ladedeckel ist deshalb
# keine feste Kurve mehr, sondern die Rückwärtsrechnung des Nachtbedarfs:
#
#   Ziel   = errechneter Nachtbedarf (Nachtdefizit + Reserve) + Marge,
#            statt pauschal 100 % — eine Sommernacht braucht selten mehr als
#            60 %, und die Stunden zwischen 60 und 100 sind die teuren.
#   Ende   = STORAGE_FULL_BY_LEAD_H vor Sonnenuntergang (voll, bevor die Nacht
#            beginnt; die letzte Stunde vor Sonnenuntergang trägt ohnehin kaum
#            noch Ertrag).
#   Start  = Ende minus der Zeit, die das Nachladen mit dem erwarteten
#            Überschuss braucht, mal STORAGE_RAMP_SAFETY. Davor hält der Deckel
#            auf dem aktuellen Stand: der Akku drängelt sich nicht vor die
#            Lasten, er lädt nur, was sonst eingespeist würde.
#
# Aufgehoben (Deckel sofort auf dem Nacht-Ziel, ohne Rampe) wird das, sobald
# Deckung vor Schonung geht: Ziel verlangt Vollladung (Nulleinspeisung/
# Vollladen), morgen wird es knapp, es ist Nacht, der Restertrag heute reicht
# nicht mehr — oder „Akkus aufladen" steht (dann ist das Nacht-Ziel ohnehin
# 100 %).
STORAGE_NIGHT_MARGIN_SOC = 10.0
STORAGE_FULL_BY_LEAD_H = 1.0
STORAGE_RAMP_SAFETY = 1.5

# Mittags-Ladepause (LOKALE Uhrzeit): zwischen diesen Zeiten reserviert der Akku
# keinen Überschuss vor den Lasten (Warmwasser, Wallbox, Wärmepumpe) — die
# Mittagsspitze gehört den Verbrauchern, deren Puffer keine Zyklenfestigkeit
# kostet. Die Pause entfällt mit derselben Begründung wie der Deckel.
STORAGE_MORNING_UNTIL_H = 11.0
STORAGE_AFTERNOON_FROM_H = 14.0

# Über allem steht: Bevor eingespeist wird, wird geladen. Bleibt nach den Lasten
# Überschuss übrig, den sonst niemand nimmt, lädt der Akku auch über den Deckel
# hinaus weiter (siehe `_storage_control`) — der Deckel ordnet also den Vorrang,
# er verschenkt keine Energie ans Netz.

# „Akkus aufladen" (T-004): volle Regel-Schrittweite beim Laden aus Überschuss,
# sobald die Akkus voll sind und nur noch voll gehalten werden — Schonung ist
# dann ausdrücklich nicht gefragt.
CONTROL_GAIN_FULL_CHARGE = 1.0

# E-Auto: Die "E-Auto laden"-Empfehlung setzt voraus, dass der Überschuss die
# physikalische Mindestladeleistung der Wallbox erreicht (min_a × Phasen ×
# Netzspannung) — darunter kann real gar nicht geladen werden. Die
# Ein-Schwelle liegt mit Sicherheitsmarge über diesem Minimum, damit die
# Empfehlung nicht sofort wieder kippt, wenn der Überschuss knapp am Minimum
# schwankt; die Aus-Schwelle ist das nackte physikalische Minimum.
EV_VOLTAGE_PER_PHASE_V = 230.0
EV_SURPLUS_MARGIN_W = 200.0
# Nachfrage-Erkennung für die Rotation mehrerer modulierbarer Lasten: Eine an-
# geschaltete Last gilt als "lädt / fragt nach", sobald ihre gemessene Leistung
# über EV_DEMAND_FLOOR_W liegt. Frisch eingeschaltete Lasten zählen für die
# Anlaufzeit EV_DEMAND_GRACE_S auch bei geringer Leistung noch als nachfragend
# (das Auto handelt den Ladestrom erst aus). Nur nachfragende Lasten (oder
# solche, die heute schon geladen haben) konkurrieren um knappe Kapazität; eine
# angesteckt-lose Wallbox verdrängt so keine ladende — sie bekäme sonst als
# "am wenigsten geladen" dauernd den Vorzug.
EV_DEMAND_FLOOR_W = 500.0
EV_DEMAND_GRACE_S = 180.0
# Eine angeschaltete Last, die nach der Anlaufzeit weiter unter EV_DEMAND_FLOOR_W
# bleibt, gilt als „leer" (kein/volles Auto) und wird für EV_EMPTY_COOLDOWN_S in
# der Rotationsrangfolge nach hinten gestellt — sie weicht damit einer real
# ladenden Last, wird aber nach Ablauf erneut kurz geprüft (der einzige Weg,
# ein zwischenzeitlich angestecktes Auto zu entdecken). Zieht sie wieder
# Leistung, entfällt der Cooldown sofort.
EV_EMPTY_COOLDOWN_S = 1800.0

# Schaltbare Lasten (nur an/aus), überschussgesteuert. SWITCH_SURPLUS_MARGIN_W ist
# die Hysterese-Marge: einschalten erst ab erwartet_w + Marge, ausschalten erst
# unter erwartet_w − Marge, damit die Empfehlung nicht am Rand flattert.
# DEFAULT_SWITCHABLE_EXPECTED_W ist die konservativ hohe Annahme der
# Leistungsaufnahme, solange eine Last noch nie im An-Zustand gemessen wurde —
# lieber später einschalten als Netzbezug provozieren; der Coordinator lernt den
# echten Wert beim ersten Lauf.
SWITCH_SURPLUS_MARGIN_W = 200.0
DEFAULT_SWITCHABLE_EXPECTED_W = 2000.0
# Ab dieser gemessenen An-Leistung lernt der Coordinator die erwartete Leistung
# einer schaltbaren Last (darunter gilt sie als „an, aber zieht nichts").
SWITCH_LEARN_FLOOR_W = 20.0
# Heizungsgekoppelte Lasten (Wärmepumpe) haben einen ausgeprägten Anlauf: Regler,
# Umwälzpumpe und Ventile ziehen ein paar hundert Watt, lange bevor der
# Kompressor auf Leistung ist. Mit dem allgemeinen 20-W-Boden würde dieser
# Zwischenstand als „erwartete Leistung" gelernt — die Last gälte fortan als
# Kleinverbraucher, würde bei minimalem Überschuss eingeschaltet und beim
# nächsten Zyklus wegen des realen Bezugs sofort wieder abgeschaltet (Takten).
SWITCH_LEARN_FLOOR_HEAT_W = 500.0
# Anlaufkarenz: erst nach dieser Laufzeit im An-Zustand ist eine Messung
# repräsentativ. Deckt zugleich den Neustartfall ab — nach einem HA-Neustart
# zeigt `last_changed` auf den Neustart, die Karenz läuft also neu an, statt
# einen zufälligen Momentanwert zu übernehmen.
SWITCH_LEARN_WARMUP_S = 300.0
# Asymmetrisches Lernen: nach oben sofort (eine unterschätzte Last provoziert
# Netzbezug), nach unten nur mit diesem Anteil pro Messung. Sonst zieht jede
# Teillast- oder Taktpause den gelernten Wert nach unten und die Last wird zu
# früh eingeschaltet.
SWITCH_LEARN_DECAY = 0.25

# Heizung (Wärmeerzeuger mit Witterungsführung). Die Rolle ist eine schaltbare
# Last mit drei Zusätzen: Frostschutz, Sommersperre und Heizkurve.
#
# Frostschutz: Unterhalb FROST_ON wird Einschalten erzwungen — an Überschuss,
# Mindestpause und Sommersperre vorbei, notfalls also aus dem Netz. Er endet
# erst wieder oberhalb FROST_OFF (Hysterese), damit die Anlage am Schwellwert
# nicht taktet. Die Werte liegen bewusst über 0 °C: Wasser gefriert bei 0, aber
# ein Heizkreis kühlt nach dem Abschalten weiter aus, und die gemessene
# Außentemperatur ist nicht die im ungedämmten Nebenraum.
DEFAULT_FROST_ON_C = 3.0
DEFAULT_FROST_OFF_C = 5.0
# Heizgrenze: oberhalb HEAT_OFF braucht das Haus keine Wärme, unterhalb
# HEAT_ON schon. Dazwischen bleibt es beim vorigen Zustand.
DEFAULT_HEAT_ON_C = 15.0
DEFAULT_HEAT_OFF_C = 18.0
# Heizkurve: Vorlauf = Fußpunkt − Außentemperatur × Steilheit, begrenzt auf
# [VLT_MIN, VLT_MAX]. Der Fußpunkt ist der Vorlauf bei 0 °C Außentemperatur;
# die Steilheit sagt, um wie viel Kelvin er je Kelvin Außenkälte steigt. Die
# Defaults beschreiben eine Fußbodenheizung — ein Heizkörperkreis braucht
# deutlich höhere Werte.
DEFAULT_CURVE_BASE_C = 32.0
DEFAULT_CURVE_SLOPE = 0.6
DEFAULT_VLT_MIN_C = 25.0
DEFAULT_VLT_MAX_C = 45.0
# Sommersperre: In diesen Monaten (einschließlich, 1 = Januar) wird Heizen nie
# empfohlen — nur der Frostschutz greift weiter. from > to läuft über den
# Jahreswechsel; gleiche Werte heißt „nur dieser eine Monat". 0 = keine Sperre.
DEFAULT_HEAT_LOCK_FROM_MONTH = 6
DEFAULT_HEAT_LOCK_TO_MONTH = 8

# PV-Ertragsfaktor (0–1) je Wetterlage, falls die Vorhersage keinen
# Bewölkungsgrad liefert. Diffuses Licht bringt auch bedeckt noch Ertrag.
WEATHER_CONDITION_FACTORS = {
    "sunny": 1.0,
    "clear-night": 1.0,
    "windy": 0.9,
    "windy-variant": 0.8,
    "partlycloudy": 0.65,
    "cloudy": 0.35,
    "fog": 0.25,
    "rainy": 0.25,
    "lightning": 0.25,
    "lightning-rainy": 0.2,
    "pouring": 0.15,
    "hail": 0.15,
    "snowy": 0.15,
    "snowy-rainy": 0.15,
    "exceptional": 0.5,
}

# Störungs-/Warnmeldungen an den Nutzer (Repair-Issue, persistente Notification,
# Reine Bewertung in strategies/alerts.py, Zustellung im Coordinator.
# Schweregrade steuern, über welche Kanäle eine Meldung läuft:
#  • ERROR   — Config-Fehler (Auto-Modus würde scheitern): Repair (zusätzlich
#              zum bestehenden Log + binary_sensor.hems_konfiguration).
#  • WARNING — Config-Warnung: bleibt Sensor + Log, kein neuer Kanal (Setup-
#              Thema, kein Betriebsalarm).
ALERT_ERROR = "error"
ALERT_WARNING = "warning"

# Schweregrad → Zustellkanäle. Config-Fehler (ERROR) werden ein Repair-Issue;
# Config-Warnungen tauchen hier bewusst nicht auf — sie bleiben Sensor + Log.
ALERT_CHANNELS = {
    ALERT_ERROR: ("repair",),
}

# Sonderzustände einer Entität, die Nichterreichbarkeit bedeuten.
STATE_UNAVAILABLE_VALUES = ("unavailable", "unknown", "none", "")
