       IDENTIFICATION DIVISION.
       PROGRAM-ID. SCHALTER.
       REMARKS. KONTOAUSKUNFT FUER DEN SCHALTER ALS FORMULAR.
                BILD BEDIENT VIER PLAETZE, LIEST VON DER PLATTE
                UND FUEHRT DAS PROTOKOLL FUER DIE REVISION.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-360.
       OBJECT-COMPUTER. IBM-360.
       SPECIAL-NAMES.
           DECIMAL-POINT IS COMMA.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       77  DATEI           PICTURE S9(9) COMPUTATIONAL.
       77  SATZNR          PICTURE S9(9) COMPUTATIONAL.
       77  KODE            PICTURE S9(9) COMPUTATIONAL.
       77  UNTEN           PICTURE S9(9) COMPUTATIONAL.
       77  OBEN            PICTURE S9(9) COMPUTATIONAL.
       77  ANZAHL1         PICTURE S9(9) COMPUTATIONAL.
       77  ANZAHL2         PICTURE S9(9) COMPUTATIONAL.
       77  GRENZE          PICTURE X(8).
       77  I               PICTURE S9(4) COMPUTATIONAL.
       77  GEWICHT         PICTURE S9(3) COMPUTATIONAL-3.
       77  SUMME           PICTURE S9(5) COMPUTATIONAL-3.
       77  QUOTIENT        PICTURE S9(5) COMPUTATIONAL-3.
       77  REST            PICTURE S9(5) COMPUTATIONAL-3.
       77  P               PICTURE S9(4) COMPUTATIONAL.
       77  MITARBEITER     PICTURE S9(4) COMPUTATIONAL VALUE ZERO.
       77  PAUSE           PICTURE S9(5) COMPUTATIONAL-3 VALUE 300.
       77  JETZT           PICTURE S9(7) COMPUTATIONAL-3.
       77  VERGANGEN       PICTURE S9(7) COMPUTATIONAL-3.
       77  Q               PICTURE S9(4) COMPUTATIONAL.
       77  Z               PICTURE S9(4) COMPUTATIONAL.
       77  J               PICTURE S9(4) COMPUTATIONAL.
       77  N-RECHTE        PICTURE S9(4) COMPUTATIONAL VALUE ZERO.
       77  ERLAUBT         PICTURE S9(3) COMPUTATIONAL-3.
       77  EINZIGE         PICTURE S9(4) COMPUTATIONAL.
       77  DARF            PICTURE X.
       77  WUNSCH          PICTURE 99.
       77  ENDZEILE        PICTURE S9(5) COMPUTATIONAL-3.
       77  KOPF-PROTOKOLL  PICTURE X(76) VALUE
           'DATUM    UHR    P PERS KONTO    VORGANG'.
       01  PLAETZE.
           02  PLATZ OCCURS 4 TIMES.
               03  P-PERS      PICTURE X(4).
               03  P-FEHLER    PICTURE S9(3) COMPUTATIONAL-3.
               03  P-ZEIT      PICTURE S9(7) COMPUTATIONAL-3.
               03  P-GRUPPE    PICTURE X.
               03  P-FUNKT     PICTURE S9(3) COMPUTATIONAL-3.
               03  P-EINZIG    PICTURE X.
               03  P-ERSTE     PICTURE S9(5) COMPUTATIONAL-3.
               03  P-ANZAHL    PICTURE S9(5) COMPUTATIONAL-3.
       01  UHRZEIT.
           02  U-STD       PICTURE 99.
           02  U-MIN       PICTURE 99.
           02  U-SEK       PICTURE 99.
       01  UHRZAHL REDEFINES UHRZEIT PICTURE 9(6).
       01  MERKE.
           02  M-TASTE     PICTURE X.
           02  M-EINGABE   PICTURE X(20).
       01  PERSONAL.
           02  PERSON OCCURS 300 TIMES.
               03  M-PERS      PICTURE X(4).
               03  M-KODE      PICTURE X(6).
               03  M-GRUPPE    PICTURE X.
       01  RECHTE.
           02  RECHT OCCURS 14 TIMES.
               03  R-NR        PICTURE 99.
               03  R-DATEI     PICTURE 9.
               03  R-NAME      PICTURE X(40).
               03  R-ZEICHEN   PICTURE X OCCURS 12 TIMES.
       01  WAHLFELD.
           02  W-1         PICTURE X.
           02  W-2         PICTURE X.
       01  WAHLZEILE.
           02  FILLER      PICTURE X(10) VALUE SPACES.
           02  WZ-NR       PICTURE Z9.
           02  FILLER      PICTURE XXX VALUE SPACES.
           02  WZ-NAME     PICTURE X(61).
       01  SEITE.
           02  FILLER      PICTURE X(6) VALUE 'ZEILE '.
           02  SE-VON      PICTURE ZZZZ9.
           02  FILLER      PICTURE X(5) VALUE ' BIS '.
           02  SE-BIS      PICTURE ZZZZ9.
           02  FILLER      PICTURE X(5) VALUE ' VON '.
           02  SE-ALLE     PICTURE ZZZZ9.
           02  FILLER      PICTURE X(29) VALUE SPACES.
       01  NOTIZ.
           02  N-DATUM     PICTURE X(8).
           02  FILLER      PICTURE X VALUE SPACE.
           02  N-ZEIT      PICTURE 9(6).
           02  FILLER      PICTURE X VALUE SPACE.
           02  N-PLATZ     PICTURE 9.
           02  FILLER      PICTURE X VALUE SPACE.
           02  N-PERS      PICTURE X(4).
           02  FILLER      PICTURE X VALUE SPACE.
           02  N-KONTO     PICTURE X(8).
           02  FILLER      PICTURE X VALUE SPACE.
           02  N-WAS       PICTURE X(20).
           02  N-WAS2 REDEFINES N-WAS.
               03  N-VORGANG   PICTURE X(11).
               03  N-FUNKT     PICTURE 99.
               03  FILLER      PICTURE X(7).
           02  FILLER      PICTURE X(28) VALUE SPACES.
       01  FORMULAR.
           02  F-PLATZ     PICTURE S9(4) COMPUTATIONAL.
           02  F-TASTE     PICTURE X.
           02  F-MASKE     PICTURE X.
           02  F-EINGABE.
               03  F-EPERS     PICTURE X(4).
               03  F-EKODE     PICTURE X(6).
               03  F-NUMMER.
                   04  ZIFFER  PICTURE 9 OCCURS 8 TIMES.
               03  F-WAHL      PICTURE XX.
           02  F-STAND     PICTURE X(10).
           02  F-PERS      PICTURE X(4).
           02  F-ANTWORT.
               03  F-KONTO     PICTURE X(8).
               03  F-NAME      PICTURE X(23).
               03  F-KUNDE     PICTURE X(6).
               03  F-ART       PICTURE X(11).
               03  F-STELLE    PICTURE X(14).
               03  F-ALT       PICTURE X(7).
               03  F-SALDO     PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
               03  F-MELDUNG   PICTURE X(60).
           02  F-TITEL     PICTURE X(40).
           02  F-GRUPPE    PICTURE X.
           02  F-KOPF      PICTURE X(76).
           02  F-ZEILE     PICTURE X(76) OCCURS 16 TIMES.
           02  F-FUSS      PICTURE X(76).
       01  SATZ.
           02  K-NUMMER    PICTURE X(8).
           02  K-NAME      PICTURE X(23).
           02  K-KUNDE     PICTURE X(6).
           02  K-ART       PICTURE X(11).
           02  K-STELLE    PICTURE X(14).
           02  K-ALT       PICTURE X(7).
           02  K-SALDO     PICTURE S9(9)V99.
       01  VORSATZ REDEFINES SATZ.
           02  FILLER      PICTURE X(8).
           02  V-STAND     PICTURE X(10).
           02  V-ANZAHL1   PICTURE 9(6).
           02  V-ANZAHL2   PICTURE 9(6).
           02  V-GRENZE    PICTURE X(8).
           02  FILLER      PICTURE X(42).
       01  PSATZ REDEFINES SATZ.
           02  X-PERS      PICTURE X(4).
           02  X-KODE      PICTURE X(6).
           02  X-GRUPPE    PICTURE X.
           02  FILLER      PICTURE X(69).
       01  RSATZ REDEFINES SATZ.
           02  Y-NR        PICTURE XX.
           02  FILLER      PICTURE X.
           02  Y-DATEI     PICTURE X.
           02  FILLER      PICTURE X.
           02  Y-NAME      PICTURE X(40).
           02  FILLER      PICTURE X.
           02  Y-ZEICHEN   PICTURE X OCCURS 12 TIMES.
           02  FILLER      PICTURE X(22).
       01  TSATZ REDEFINES SATZ.
           02  T-ZEILE     PICTURE X(76).
           02  FILLER      PICTURE X(4).
       PROCEDURE DIVISION.
       ANFANG.
           MOVE 1 TO DATEI SATZNR.
           CALL 'LIES' USING DATEI SATZNR SATZ KODE.
           IF KODE NOT = ZERO STOP RUN.
           MOVE V-STAND TO F-STAND.
           MOVE V-ANZAHL1 TO ANZAHL1.
           MOVE V-ANZAHL2 TO ANZAHL2.
           MOVE V-GRENZE TO GRENZE.
           MOVE 3 TO DATEI.
           MOVE 1 TO SATZNR.
       PERSONAL-LADEN.
           CALL 'LIES' USING DATEI SATZNR SATZ KODE.
           IF KODE = ZERO AND SATZNR LESS 301
               MOVE X-PERS TO M-PERS (SATZNR)
               MOVE X-KODE TO M-KODE (SATZNR)
               MOVE X-GRUPPE TO M-GRUPPE (SATZNR)
               MOVE SATZNR TO MITARBEITER
               ADD 1 TO SATZNR
               GO TO PERSONAL-LADEN.
           MOVE 7 TO DATEI.
           MOVE 2 TO SATZNR.
       RECHTE-LADEN.
           CALL 'LIES' USING DATEI SATZNR SATZ KODE.
           IF KODE = ZERO AND Y-NR NUMERIC AND SATZNR LESS 16
               ADD 1 TO N-RECHTE
               MOVE Y-NR TO R-NR (N-RECHTE)
               MOVE Y-DATEI TO R-DATEI (N-RECHTE)
               MOVE Y-NAME TO R-NAME (N-RECHTE)
               PERFORM ZEICHEN-LADEN
                   VARYING J FROM 1 BY 1 UNTIL J GREATER 12
               ADD 1 TO SATZNR
               GO TO RECHTE-LADEN.
           PERFORM RAEUMEN VARYING P FROM 1 BY 1 UNTIL P GREATER 4.
           MOVE ZERO TO F-PLATZ.
      *    JEDES EREIGNIS KOMMT HIER AN, VON WELCHEM PLATZ AUCH IMMER.
       WARTEN.
           CALL 'DIALOG' USING FORMULAR.
           MOVE F-PLATZ TO P.
      *    WER FUENF MINUTEN NICHTS TUT, WIRD ABGEMELDET.
           MOVE TIME-OF-DAY TO UHRZAHL.
           COMPUTE JETZT = (U-STD * 60 + U-MIN) * 60 + U-SEK.
           PERFORM PAUSE-PRUEFEN THRU PAUSE-ENDE
               VARYING Q FROM 1 BY 1 UNTIL Q GREATER 4.
           MOVE P TO F-PLATZ.
           IF P = ZERO GO TO WARTEN.
           MOVE JETZT TO P-ZEIT (P).
           MOVE SPACES TO F-ANTWORT.
           IF F-TASTE = 'N'
               PERFORM RAEUMEN
               GO TO ANMELDUNG-ZEIGEN.
           IF F-TASTE = 'X' GO TO FREIGEBEN.
           IF F-TASTE = '3'
               IF P-PERS (P) = SPACES OR P-FUNKT (P) = ZERO
                       OR P-EINZIG (P) = 'J'
                   GO TO FREIGEBEN
               ELSE
                   MOVE ZERO TO P-FUNKT (P)
                   MOVE SPACE TO F-TASTE.
           IF P-PERS (P) = SPACES GO TO ANMELDEN.
           MOVE P-PERS (P) TO F-PERS.
           MOVE P-GRUPPE (P) TO F-GRUPPE.
           IF P-FUNKT (P) = 1 NEXT SENTENCE ELSE GO TO TEXTBILD.
           MOVE 'K' TO F-MASKE.
           IF F-TASTE = 'E' GO TO AUSKUNFT.
       LEERES-FORMULAR.
           MOVE 'BITTE KONTONUMMER EINGEBEN' TO F-MELDUNG.
           GO TO WARTEN.
      *    AUSWAHL UND BERICHTE: EIN BILD MIT SECHZEHN ZEILEN TEXT.
       TEXTBILD.
           MOVE 'T' TO F-MASKE.
           IF F-TASTE = 'E' AND F-WAHL NOT = SPACES GO TO WAEHLEN.
           IF P-FUNKT (P) = ZERO GO TO MENUE.
           IF F-TASTE = '8'
               COMPUTE ENDZEILE = P-ERSTE (P) + 16
               IF ENDZEILE NOT GREATER P-ANZAHL (P)
                   MOVE ENDZEILE TO P-ERSTE (P).
           IF F-TASTE = '7' SUBTRACT 16 FROM P-ERSTE (P).
           IF P-ERSTE (P) LESS 1 MOVE 1 TO P-ERSTE (P).
           MOVE P-FUNKT (P) TO WUNSCH.
           PERFORM FUNKTION-SUCHEN THRU FUNKTION-GESUCHT.
           GO TO BERICHT-ZEIGEN.
       MENUE.
           MOVE 'BITTE FUNKTION WAEHLEN' TO F-MELDUNG.
       MENUE-ZEIGEN.
           PERFORM LEEREN VARYING I FROM 1 BY 1 UNTIL I GREATER 16.
           MOVE 'AUSWAHL' TO F-TITEL.
           MOVE '         NR   FUNKTION' TO F-KOPF.
           MOVE 'EINGABE = WAEHLEN   PF3 = BILDSCHIRM FREIGEBEN'
               TO F-FUSS.
           MOVE 1 TO I.
           PERFORM MENUEZEILE THRU MENUEZEILE-ENDE
               VARYING Z FROM 1 BY 1 UNTIL Z GREATER N-RECHTE.
           IF I = 1 MOVE 'FUER SIE IST NOCH KEINE FUNKTION FREIGEGEBEN'
               TO F-MELDUNG.
           GO TO WARTEN.
       MENUEZEILE.
           PERFORM RECHT-PRUEFEN.
           IF DARF NOT = 'J' GO TO MENUEZEILE-ENDE.
           MOVE R-NR (Z) TO WZ-NR.
           MOVE R-NAME (Z) TO WZ-NAME.
           ADD 1 TO I.
           MOVE WAHLZEILE TO F-ZEILE (I).
       MENUEZEILE-ENDE.
           EXIT.
       LEEREN.
           MOVE SPACES TO F-ZEILE (I).
       ZEICHEN-LADEN.
           MOVE Y-ZEICHEN (J) TO R-ZEICHEN (N-RECHTE, J).
      *    DARF DIE GRUPPE DIESES PLATZES DIE FUNKTION Z BENUTZEN?
       RECHT-PRUEFEN.
           MOVE 'N' TO DARF.
           PERFORM ZEICHEN-PRUEFEN
               VARYING J FROM 1 BY 1 UNTIL J GREATER 12.
       ZEICHEN-PRUEFEN.
           IF R-ZEICHEN (Z, J) = P-GRUPPE (P) MOVE 'J' TO DARF.
       FUNKTION-SUCHEN.
           MOVE 1 TO Z.
       FUNKTION-WEITER.
           IF Z GREATER N-RECHTE GO TO FUNKTION-GESUCHT.
           IF R-NR (Z) = WUNSCH GO TO FUNKTION-GESUCHT.
           ADD 1 TO Z.
           GO TO FUNKTION-WEITER.
       FUNKTION-GESUCHT.
           EXIT.
       WAEHLEN.
           MOVE F-WAHL TO WAHLFELD.
           IF W-2 = SPACE
               MOVE W-1 TO W-2
               MOVE ZERO TO W-1.
           IF WAHLFELD NOT NUMERIC
               MOVE ZERO TO P-FUNKT (P)
               MOVE 'BITTE DIE NUMMER EINER FUNKTION EINGEBEN'
                   TO F-MELDUNG
               GO TO MENUE-ZEIGEN.
           MOVE WAHLFELD TO WUNSCH.
           PERFORM FUNKTION-SUCHEN THRU FUNKTION-GESUCHT.
           MOVE 'N' TO DARF.
           IF Z NOT GREATER N-RECHTE PERFORM RECHT-PRUEFEN.
           MOVE P-PERS (P) TO N-PERS.
           MOVE SPACES TO N-KONTO.
           IF DARF = 'J' GO TO OEFFNEN.
           MOVE ZERO TO P-FUNKT (P).
           MOVE 'VERWEIGERT' TO N-VORGANG.
           MOVE WUNSCH TO N-FUNKT.
           PERFORM NOTIEREN.
           IF KODE NOT = ZERO GO TO PROTOKOLL-GESTOERT.
           MOVE 'DIESE FUNKTION IST FUER SIE NICHT FREIGEGEBEN'
               TO F-MELDUNG.
           GO TO MENUE-ZEIGEN.
       OEFFNEN.
           IF WUNSCH = 1
               MOVE 1 TO P-FUNKT (P)
               MOVE 'K' TO F-MASKE
               GO TO LEERES-FORMULAR.
           MOVE 'BERICHT' TO N-VORGANG.
           MOVE WUNSCH TO N-FUNKT.
           PERFORM NOTIEREN.
           IF KODE NOT = ZERO GO TO PROTOKOLL-GESTOERT.
           MOVE WUNSCH TO P-FUNKT (P).
      *    WIE VIELE SAETZE HAT DIE DATEI? OBEN IST IMMER ZU HOCH.
           MOVE R-DATEI (Z) TO DATEI.
           MOVE ZERO TO UNTEN.
           MOVE 65536 TO OBEN.
       ZAEHLEN.
           COMPUTE SATZNR = (UNTEN + OBEN) / 2.
           IF SATZNR GREATER UNTEN
               CALL 'LIES' USING DATEI SATZNR SATZ KODE
               IF KODE = ZERO
                   MOVE SATZNR TO UNTEN
                   GO TO ZAEHLEN
               ELSE
                   MOVE SATZNR TO OBEN
                   GO TO ZAEHLEN.
           MOVE UNTEN TO P-ANZAHL (P).
           MOVE 1 TO P-ERSTE (P).
      *    DER ERSTE SATZ IST DIE UEBERSCHRIFT, NUR NICHT IM PROTOKOLL.
      *    DAS PROTOKOLL BEGINNT AM ENDE, BEIM NEUESTEN.
           IF DATEI = 8
               IF UNTEN GREATER 16
                   COMPUTE P-ERSTE (P) = UNTEN - 15
               ELSE
                   NEXT SENTENCE
           ELSE
               SUBTRACT 1 FROM P-ANZAHL (P).
       BERICHT-ZEIGEN.
           MOVE R-DATEI (Z) TO DATEI.
           MOVE R-NAME (Z) TO F-TITEL.
           MOVE
           'PF7 = ZURUECK  PF8 = WEITER  PF3 = AUSWAHL  ODER NUMMER'
               TO F-FUSS.
           PERFORM LEEREN VARYING I FROM 1 BY 1 UNTIL I GREATER 16.
           MOVE KOPF-PROTOKOLL TO F-KOPF.
           MOVE 1 TO SATZNR.
           IF DATEI NOT = 8
               CALL 'LIES' USING DATEI SATZNR SATZ KODE
               MOVE T-ZEILE TO F-KOPF
               ADD 1 TO SATZNR.
           COMPUTE SATZNR = SATZNR + P-ERSTE (P) - 1.
           COMPUTE ENDZEILE = P-ERSTE (P) + 15.
           IF ENDZEILE GREATER P-ANZAHL (P)
               MOVE P-ANZAHL (P) TO ENDZEILE.
           COMPUTE J = ENDZEILE - P-ERSTE (P) + 1.
           PERFORM BERICHTSZEILE
               VARYING I FROM 1 BY 1 UNTIL I GREATER J.
           MOVE P-ERSTE (P) TO SE-VON.
           MOVE ENDZEILE TO SE-BIS.
           MOVE P-ANZAHL (P) TO SE-ALLE.
           MOVE SEITE TO F-MELDUNG.
           IF P-ANZAHL (P) = ZERO
               MOVE 'DER BERICHT IST LEER ODER FEHLT' TO F-MELDUNG.
           GO TO WARTEN.
       BERICHTSZEILE.
           CALL 'LIES' USING DATEI SATZNR SATZ KODE.
           IF KODE = ZERO MOVE T-ZEILE TO F-ZEILE (I).
           ADD 1 TO SATZNR.
       RAEUMEN.
           MOVE SPACES TO P-PERS (P) P-GRUPPE (P) P-EINZIG (P).
           MOVE ZERO TO P-FUNKT (P) P-ERSTE (P) P-ANZAHL (P).
           MOVE ZERO TO P-FEHLER (P).
       PAUSE-PRUEFEN.
           IF P-PERS (Q) = SPACES GO TO PAUSE-ENDE.
           COMPUTE VERGANGEN = JETZT - P-ZEIT (Q).
           IF VERGANGEN LESS ZERO ADD 86400 TO VERGANGEN.
           IF VERGANGEN LESS PAUSE GO TO PAUSE-ENDE.
           MOVE 'ABMELDUNG PAUSE' TO N-WAS.
           MOVE P-PERS (Q) TO N-PERS.
           MOVE SPACES TO N-KONTO.
           MOVE CURRENT-DATE TO N-DATUM.
           MOVE UHRZAHL TO N-ZEIT.
           MOVE Q TO N-PLATZ.
           CALL 'NOTIERE' USING NOTIZ KODE.
           MOVE SPACES TO P-PERS (Q) P-GRUPPE (Q) P-EINZIG (Q).
           MOVE ZERO TO P-FUNKT (Q).
           MOVE ZERO TO P-FEHLER (Q).
      *    KAM GERADE VON HIER EINE TASTE, FOLGT DIE ANMELDUNG OHNEHIN.
           IF Q = P
               MOVE 'N' TO F-TASTE
               GO TO PAUSE-ENDE.
           MOVE F-TASTE TO M-TASTE.
           MOVE F-EINGABE TO M-EINGABE.
           MOVE Q TO F-PLATZ.
           MOVE 'Z' TO F-TASTE.
           MOVE 'A' TO F-MASKE.
           MOVE SPACES TO F-ANTWORT.
           MOVE 'NACH EINER PAUSE ABGEMELDET - BITTE NEU ANMELDEN'
               TO F-MELDUNG.
           CALL 'DIALOG' USING FORMULAR.
           MOVE M-TASTE TO F-TASTE.
           MOVE M-EINGABE TO F-EINGABE.
       PAUSE-ENDE.
           EXIT.
       FREIGEBEN.
           IF P-PERS (P) NOT = SPACES
               MOVE 'ABMELDUNG' TO N-WAS
               MOVE P-PERS (P) TO N-PERS
               MOVE SPACES TO N-KONTO
               PERFORM NOTIEREN.
           PERFORM RAEUMEN.
           CALL 'TRENNE' USING FORMULAR.
      *    EIN FESTES TERMINAL BLEIBT DA UND ZEIGT DIE ANMELDUNG,
      *    AM WAEHLANSCHLUSS IST NIEMAND MEHR, DER SIE SIEHT.
           MOVE SPACES TO F-ANTWORT.
       ANMELDUNG-ZEIGEN.
           MOVE 'A' TO F-MASKE.
           MOVE 'BITTE ANMELDEN' TO F-MELDUNG.
           GO TO WARTEN.
       ANMELDEN.
           IF F-TASTE NOT = 'E' OR F-EPERS = SPACES
               GO TO ANMELDUNG-ZEIGEN.
           MOVE 1 TO I.
       MITARBEITER-SUCHEN.
           IF I NOT GREATER MITARBEITER
               IF F-EPERS NOT = M-PERS (I)
                   ADD 1 TO I
                   GO TO MITARBEITER-SUCHEN.
           MOVE F-EPERS TO N-PERS.
           MOVE SPACES TO N-KONTO.
           IF I GREATER MITARBEITER GO TO ANMELDUNG-FALSCH.
           IF F-EKODE NOT = M-KODE (I) GO TO ANMELDUNG-FALSCH.
           MOVE 'ANMELDUNG' TO N-WAS.
           PERFORM NOTIEREN.
           IF KODE NOT = ZERO GO TO PROTOKOLL-GESTOERT.
           MOVE F-EPERS TO P-PERS (P) F-PERS.
           MOVE ZERO TO P-FEHLER (P).
           MOVE M-GRUPPE (I) TO P-GRUPPE (P) F-GRUPPE.
           MOVE ZERO TO ERLAUBT P-FUNKT (P).
           PERFORM RECHTE-ZAEHLEN
               VARYING Z FROM 1 BY 1 UNTIL Z GREATER N-RECHTE.
      *    WER NUR AUSKUNFT GEBEN DARF, BRAUCHT KEINE AUSWAHL.
           IF ERLAUBT = 1 AND EINZIGE = 1
               MOVE 1 TO P-FUNKT (P)
               MOVE 'J' TO P-EINZIG (P)
               MOVE 'K' TO F-MASKE
               GO TO LEERES-FORMULAR.
           MOVE 'T' TO F-MASKE.
           GO TO MENUE.
       RECHTE-ZAEHLEN.
           PERFORM RECHT-PRUEFEN.
           IF DARF = 'J'
               ADD 1 TO ERLAUBT
               MOVE R-NR (Z) TO EINZIGE.
       ANMELDUNG-FALSCH.
           MOVE 'ANMELDUNG FALSCH' TO N-WAS.
           PERFORM NOTIEREN.
           ADD 1 TO P-FEHLER (P).
           IF P-FEHLER (P) GREATER 2 GO TO FREIGEBEN.
           MOVE 'A' TO F-MASKE.
           MOVE 'PERSONALNUMMER ODER GEHEIMZAHL FALSCH' TO F-MELDUNG.
           GO TO WARTEN.
       PROTOKOLL-GESTOERT.
           PERFORM RAEUMEN.
           MOVE SPACES TO F-ANTWORT.
           MOVE 'A' TO F-MASKE.
           MOVE 'KEIN PROTOKOLL, KEINE AUSKUNFT - BITTE EDV RUFEN'
               TO F-MELDUNG.
           GO TO WARTEN.
       NOTIEREN.
           MOVE CURRENT-DATE TO N-DATUM.
           MOVE TIME-OF-DAY TO N-ZEIT.
           MOVE P TO N-PLATZ.
           CALL 'NOTIERE' USING NOTIZ KODE.
       AUSKUNFT.
           IF F-NUMMER = SPACES GO TO LEERES-FORMULAR.
           MOVE P-PERS (P) TO N-PERS.
           MOVE F-NUMMER TO N-KONTO.
           MOVE F-NUMMER TO F-KONTO.
           IF F-NUMMER NOT NUMERIC
               MOVE 'BITTE ACHT ZIFFERN EINGEBEN' TO F-MELDUNG
               GO TO WARTEN.
           MOVE ZERO TO SUMME.
           PERFORM ADDIEREN VARYING I FROM 1 BY 1 UNTIL I GREATER 7.
           DIVIDE 11 INTO SUMME GIVING QUOTIENT.
           COMPUTE REST = SUMME - QUOTIENT * 11.
           IF REST NOT = ZERO COMPUTE REST = 11 - REST.
           IF REST NOT = ZIFFER (8)
               MOVE 'PRUEFZIFFER FALSCH - BITTE NUMMER VERGLEICHEN'
                   TO F-MELDUNG
               GO TO WARTEN.
           MOVE 'AUSKUNFT' TO N-WAS.
           PERFORM NOTIEREN.
           IF KODE NOT = ZERO GO TO PROTOKOLL-GESTOERT.
           MOVE 1 TO DATEI.
           MOVE 2 TO UNTEN.
           MOVE ANZAHL1 TO OBEN.
           IF F-NUMMER GREATER GRENZE
               MOVE 2 TO DATEI
               MOVE 1 TO UNTEN
               MOVE ANZAHL2 TO OBEN.
       SUCHEN.
           IF UNTEN GREATER OBEN
               MOVE 'KEIN OFFENES KONTO MIT DIESER NUMMER' TO F-MELDUNG
               GO TO WARTEN.
           COMPUTE SATZNR = (UNTEN + OBEN) / 2.
           CALL 'LIES' USING DATEI SATZNR SATZ KODE.
           IF KODE NOT = ZERO
               MOVE 'LESEFEHLER AUF DER PLATTE - BITTE EDV RUFEN'
                   TO F-MELDUNG
               GO TO WARTEN.
           IF K-NUMMER LESS F-NUMMER
               COMPUTE UNTEN = SATZNR + 1
               GO TO SUCHEN.
           IF K-NUMMER GREATER F-NUMMER
               COMPUTE OBEN = SATZNR - 1
               GO TO SUCHEN.
           MOVE K-NAME TO F-NAME.
           MOVE K-KUNDE TO F-KUNDE.
           MOVE K-ART TO F-ART.
           MOVE K-STELLE TO F-STELLE.
           MOVE K-ALT TO F-ALT.
           MOVE K-SALDO TO F-SALDO.
           GO TO WARTEN.
       ADDIEREN.
           COMPUTE GEWICHT = 9 - I.
           COMPUTE SUMME = SUMME + ZIFFER (I) * GEWICHT.
