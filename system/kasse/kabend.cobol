       IDENTIFICATION DIVISION.
       PROGRAM-ID. KABEND.
       REMARKS. NACH KASSENSCHLUSS: DAS JOURNAL DES TAGES GEHT IN DIE
                ABENDLAEUFE. ZUERST WIRD ES GANZ GEPRUEFT (NUMMERN
                OHNE LUECKE, EIN TAG, ALT UND NEU PASSEN), ERST DANN
                ETWAS GESCHRIEBEN: AUFTRAEGE FUER DIE GIROKONTEN,
                KARTEN FUER DIE SPARKONTEN MIT EINER KOPFKARTE K,
                DIE SPERREN VON HEUTE ABEND, EINE KOPIE DES JOURNALS
                FUER DAS ARCHIV UND DIE KASSENABSTIMMUNG.
                WAS AN DER KASSE BEZAHLT IST, IST WEG: SCHALTER F,
                DER ABENDLAUF BUCHT ES OHNE NEUE PRUEFUNG.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
       SPECIAL-NAMES.
           DECIMAL-POINT IS COMMA.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT TAGK    ASSIGN TO UT-S-TAGK.
           SELECT JOURNAL ASSIGN TO DA-R-JOURNAL
               ACCESS IS SEQUENTIAL.
           SELECT SPERALT ASSIGN TO UT-S-SPERALT.
           SELECT SPERNEU ASSIGN TO UT-S-SPERNEU.
           SELECT GIROAUF ASSIGN TO UT-S-GIROAUF.
           SELECT SPARKAR ASSIGN TO UT-S-SPARKAR.
           SELECT ARCHIV  ASSIGN TO UT-S-ARCHIV.
           SELECT LISTE   ASSIGN TO UT-S-LISTE.
       DATA DIVISION.
       FILE SECTION.
       FD  TAGK    LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS TSATZ.
      *    HEUTE JJMMTT, LETZTER TAG EINER NEUEN SCHECKSPERRE JJMMTT
       01  TSATZ.
           02  T-TAG.
               03  T-JJ        PICTURE 99.
               03  T-MM        PICTURE 99.
               03  T-TT        PICTURE 99.
           02  T-HALB          PICTURE X(6).
           02  FILLER          PICTURE X(68).
       FD  JOURNAL LABEL RECORDS ARE STANDARD
           RECORDING MODE IS F  DATA RECORD IS J-SATZ.
           COPY JOURNAL.
       FD  SPERALT LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS SALT.
       01  SALT                PICTURE X(80).
       FD  SPERNEU LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS SNEU.
       01  SNEU                PICTURE X(80).
       FD  GIROAUF LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS GSATZ.
       01  GSATZ               PICTURE X(80).
       FD  SPARKAR LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS KSATZ.
       01  KSATZ               PICTURE X(80).
       FD  ARCHIV  LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS ASATZ.
       01  ASATZ               PICTURE X(100).
       FD  LISTE   LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS LZEILE.
       01  LZEILE              PICTURE X(121).
       WORKING-STORAGE SECTION.
       77  N                   PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-GIRO              PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-SPAR              PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-SPERR             PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-WEG               PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-S                 PICTURE S9(4) COMPUTATIONAL VALUE 0.
       77  I                   PICTURE S9(4) COMPUTATIONAL.
       77  P                   PICTURE S9(4) COMPUTATIONAL.
       77  HOCH                PICTURE S9(4) COMPUTATIONAL.
       77  MERK-I              PICTURE S9(4) COMPUTATIONAL.
       77  F-VON               PICTURE 9(8).
       77  F-BIS               PICTURE 9(8).
       77  R-VON               PICTURE 9(8).
       77  R-BIS               PICTURE 9(8).
       77  G-EIN               PICTURE S9(11)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  G-AUS               PICTURE S9(11)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  S-EIN               PICTURE S9(11)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  S-AUS               PICTURE S9(11)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  SOLL                PICTURE S9(11)V99 COMPUTATIONAL-3.
       77  SCHECK              PICTURE 9(8).
       77  A-N                 PICTURE ZZZ.ZZ9.
       77  A-1                 PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
       77  A-2                 PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
      *    ALLE SPERREN, NACH KONTO SORTIERT
       01  TAFEL.
           02  SP OCCURS 1001 TIMES.
               03  S-KONTO     PICTURE X(8).
               03  S-ART       PICTURE X.
               03  S-VON       PICTURE X(8).
               03  S-BIS       PICTURE X(8).
               03  S-AB        PICTURE X(6).
               03  S-ENDE      PICTURE X(6).
       01  SPERRE.
           02  P-KONTO         PICTURE X(8).
           02  P-ART           PICTURE X.
           02  P-VON           PICTURE X(8).
           02  P-BIS           PICTURE X(8).
           02  P-AB            PICTURE X(6).
           02  P-ENDE          PICTURE X(6).
           02  FILLER          PICTURE X(43) VALUE SPACES.
       01  PLAETZE.
           02  PL OCCURS 50 TIMES.
               03  L-EIN       PICTURE S9(9)V99 COMPUTATIONAL-3.
               03  L-AUS       PICTURE S9(9)V99 COMPUTATIONAL-3.
               03  L-N         PICTURE S9(7)    COMPUTATIONAL-3.
       01  AUFTRAG.
           02  A-BELEG         PICTURE 9(8).
           02  A-ART           PICTURE XX.
           02  A-SOLL          PICTURE X(8).
           02  A-HABEN         PICTURE X(8).
           02  A-BETRAG        PICTURE 9(9)V99.
           02  A-MUSS          PICTURE X.
           02  A-SNR           PICTURE X(8).
           02  FILLER          PICTURE X(34) VALUE SPACES.
       01  KARTE.
           02  K-NUMMER        PICTURE X(8).
           02  K-ART           PICTURE X.
           02  K-BETRAG        PICTURE 9(7)V99.
           02  K-BELEG         PICTURE 9(6).
           02  K-DATUM.
               03  K-TT        PICTURE 99.
               03  K-MM        PICTURE 99.
               03  K-JJ        PICTURE 99.
           02  FILLER          PICTURE X(50) VALUE SPACES.
       01  LESEKARTE.
           02  FILLER          PICTURE X(20) VALUE
               ':READ KASSE DATEN A1'.
           02  FILLER          PICTURE X(60) VALUE SPACES.
      *    HINTER DEM JOB STANZT DAS SYSTEM LEERE KARTEN; SIE KOMMEN
      *    BEI CMS IN EINE EIGENE DATEI
       01  RESTKARTE.
           02  FILLER          PICTURE X(20) VALUE
               ':READ REST DATEN A1'.
           02  FILLER          PICTURE X(60) VALUE SPACES.
       01  KOPFKARTE.
           02  FILLER          PICTURE XXX VALUE 'K00'.
           02  C-DATUM         PICTURE X(6).
           02  C-ANZAHL        PICTURE 9(5).
           02  C-EIN           PICTURE 9(9)V99.
           02  C-AUS           PICTURE 9(9)V99.
           02  FILLER          PICTURE X(44) VALUE SPACES.
       01  KOPF.
           02  FILLER          PICTURE X VALUE '1'.
           02  FILLER          PICTURE X(48) VALUE
               'EBERSBRUECKER BANK AG   KASSENABSTIMMUNG VOM'.
           02  H-TT            PICTURE 99.
           02  FILLER          PICTURE X VALUE '.'.
           02  H-MM            PICTURE 99.
           02  FILLER          PICTURE X(3) VALUE '.19'.
           02  H-JJ            PICTURE 99.
           02  FILLER          PICTURE X(62) VALUE SPACES.
       01  TITEL.
           02  FILLER          PICTURE X VALUE '0'.
           02  FILLER          PICTURE X(48) VALUE
               'PLATZ   BUCHUNGEN      EINZAHLUNGEN'.
           02  FILLER          PICTURE X(72) VALUE
               '    AUSZAHLUNGEN         DIFFERENZ'.
       01  PLATZZEILE.
           02  FILLER          PICTURE X(4) VALUE SPACES.
           02  Q-PLATZ         PICTURE Z9.
           02  FILLER          PICTURE X(6) VALUE SPACES.
           02  Q-N             PICTURE ZZZ.ZZ9.
           02  FILLER          PICTURE XX VALUE SPACES.
           02  Q-EIN           PICTURE ZZZ.ZZZ.ZZ9,99-.
           02  FILLER          PICTURE X(3) VALUE SPACES.
           02  Q-AUS           PICTURE ZZZ.ZZZ.ZZ9,99-.
           02  FILLER          PICTURE X(3) VALUE SPACES.
           02  Q-DIFF          PICTURE ZZZ.ZZZ.ZZ9,99-.
           02  FILLER          PICTURE X(49) VALUE SPACES.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT TAGK.
           READ TAGK AT END GO TO KEIN-TAG.
           PERFORM PLATZ-NULL VARYING P FROM 1 BY 1 UNTIL P GREATER 50.
      * ---- ERSTER DURCHGANG: NUR PRUEFEN ----
           OPEN INPUT JOURNAL.
       PRUEFEN.
           READ JOURNAL AT END GO TO GEPRUEFT.
           IF J-TAG NOT = T-TAG GO TO GEPRUEFT.
           ADD 1 TO N.
           IF J-NR NOT = N
               DISPLAY '*** LUECKE IM JOURNAL VOR ' J-NR
               GO TO FALSCH.
           IF J-ART NOT = '+' AND J-ART NOT = '-' GO TO PRUEFEN.
           IF J-ART = '+' ADD J-VOR J-BETRAG GIVING SOLL
           ELSE SUBTRACT J-BETRAG FROM J-VOR GIVING SOLL.
           IF SOLL NOT = J-NACH OR J-BETRAG NOT GREATER 0
               DISPLAY '*** SALDO PASST NICHT, ZEILE ' J-NR
               GO TO FALSCH.
           IF J-SPARTE = 'S'
               ADD 1 TO N-SPAR
               IF J-ART = '+' ADD J-BETRAG TO S-EIN
               ELSE ADD J-BETRAG TO S-AUS
           ELSE
               ADD 1 TO N-GIRO
               IF J-ART = '+' ADD J-BETRAG TO G-EIN
               ELSE ADD J-BETRAG TO G-AUS.
           MOVE J-PLATZ TO P.
           ADD 1 TO L-N (P).
           IF J-ART = '+' ADD J-BETRAG TO L-EIN (P)
           ELSE ADD J-BETRAG TO L-AUS (P).
           GO TO PRUEFEN.
       GEPRUEFT.
           CLOSE JOURNAL.
           IF N = 0 DISPLAY '*** KEIN JOURNAL VON ' T-TAG
               GO TO FALSCH.
      * ---- DIE SPERREN VON GESTERN; ABGELAUFENE FALLEN WEG ----
           OPEN INPUT SPERALT.
       SPERREN-LESEN.
           READ SPERALT INTO SPERRE AT END GO TO SPERREN-DA.
           IF P-ENDE NOT GREATER T-TAG ADD 1 TO N-WEG
               GO TO SPERREN-LESEN.
           PERFORM EINREIHEN THRU EINGEREIHT.
           GO TO SPERREN-LESEN.
       SPERREN-DA.
           CLOSE SPERALT.
      * ---- ZWEITER DURCHGANG: SCHREIBEN ----
           OPEN INPUT JOURNAL OUTPUT GIROAUF SPARKAR ARCHIV.
           MOVE T-TT TO K-TT. MOVE T-MM TO K-MM. MOVE T-JJ TO K-JJ.
           MOVE K-DATUM TO C-DATUM.
           MOVE N-SPAR TO C-ANZAHL.
           MOVE S-EIN TO C-EIN. MOVE S-AUS TO C-AUS.
           WRITE KSATZ FROM LESEKARTE.
           WRITE KSATZ FROM KOPFKARTE.
       SCHREIBEN.
           READ JOURNAL AT END GO TO FERTIG.
           IF J-TAG NOT = T-TAG GO TO FERTIG.
           WRITE ASATZ FROM J-SATZ.
           IF J-ART = '+' OR J-ART = '-' GO TO BUCHUNG.
           IF J-ART = 'C' OR J-ART = 'G' OR J-ART = 'V'
               OR J-ART = 'K' OR J-ART = 'F'
               ADD 1 TO N-SPERR
               PERFORM SPERREN THRU GESPERRT.
           GO TO SCHREIBEN.
       BUCHUNG.
           IF J-SPARTE = 'S' GO TO SPARBUCHUNG.
           MOVE SPACES TO A-SOLL A-HABEN.
           ADD 90000000 J-NR GIVING A-BELEG.
           MOVE J-BETRAG TO A-BETRAG.
           MOVE J-BELEG TO A-SNR.
           MOVE 'F' TO A-MUSS.
           IF J-ART = '+' MOVE J-KONTO TO A-HABEN
               MOVE '01' TO A-ART
           ELSE MOVE J-KONTO TO A-SOLL
               IF J-BELEG = SPACES MOVE '07' TO A-ART
               ELSE MOVE '13' TO A-ART.
           WRITE GSATZ FROM AUFTRAG.
           GO TO SCHREIBEN.
       SPARBUCHUNG.
           MOVE J-KONTO TO K-NUMMER.
           MOVE J-BETRAG TO K-BETRAG.
           ADD 900000 J-NR GIVING K-BELEG.
           IF J-ART = '+' MOVE 'E' TO K-ART ELSE MOVE 'A' TO K-ART.
           WRITE KSATZ FROM KARTE.
           GO TO SCHREIBEN.
      *    C, G: SCHECKS SPERREN, FREIGEBEN. V: KEINE BELASTUNG,
      *    K: GANZES KONTO, F: BEIDES AUFHEBEN
       SPERREN.
           MOVE J-KONTO TO P-KONTO.
           MOVE SPACES TO P-VON P-BIS.
           MOVE T-TAG TO P-AB.
           IF J-ART = 'C'
               MOVE 'S' TO P-ART
               MOVE J-BELEG TO P-VON SCHECK
               COMPUTE SCHECK = SCHECK + J-BETRAG - 1
               MOVE SCHECK TO P-BIS
               MOVE T-HALB TO P-ENDE
               PERFORM EINREIHEN THRU EINGEREIHT
               GO TO GESPERRT.
           IF J-ART = 'V' OR J-ART = 'K'
               MOVE 'D' TO P-ART
               IF J-ART = 'K' MOVE 'K' TO P-ART.
           IF J-ART = 'V' OR J-ART = 'K'
               MOVE '991231' TO P-ENDE
               PERFORM EINREIHEN THRU EINGEREIHT
               GO TO GESPERRT.
           IF J-ART = 'G'
               MOVE J-BELEG TO F-VON
               COMPUTE F-BIS = F-VON + J-BETRAG - 1.
           PERFORM AUFHEBEN THRU AUFGEHOBEN
               VARYING I FROM 1 BY 1 UNTIL I GREATER N-S.
           PERFORM ZUSAMMEN.
       GESPERRT.
           EXIT.
       AUFHEBEN.
           IF S-KONTO (I) NOT = J-KONTO GO TO AUFGEHOBEN.
           IF J-ART = 'F'
               IF S-ART (I) NOT = 'S' MOVE 'X' TO S-ART (I)
                   GO TO AUFGEHOBEN
               ELSE GO TO AUFGEHOBEN.
           IF S-ART (I) NOT = 'S' GO TO AUFGEHOBEN.
      *    NUR DIE GENANNTEN SCHECKS WERDEN FREI, DER REST DER REIHE
      *    BLEIBT GESPERRT
           MOVE S-VON (I) TO R-VON.
           MOVE S-BIS (I) TO R-BIS.
           IF R-BIS LESS F-VON OR R-VON GREATER F-BIS
               GO TO AUFGEHOBEN.
           IF R-VON NOT LESS F-VON AND R-BIS NOT GREATER F-BIS
               MOVE 'X' TO S-ART (I)
               GO TO AUFGEHOBEN.
           IF R-VON NOT LESS F-VON
               ADD 1 F-BIS GIVING SCHECK
               MOVE SCHECK TO S-VON (I)
               GO TO AUFGEHOBEN.
           SUBTRACT 1 FROM F-VON GIVING SCHECK.
           MOVE SCHECK TO S-BIS (I).
           IF R-BIS NOT GREATER F-BIS GO TO AUFGEHOBEN.
           MOVE I TO MERK-I.
           MOVE S-AB (I) TO P-AB.
           MOVE S-ENDE (I) TO P-ENDE.
           MOVE 'S' TO P-ART.
           ADD 1 F-BIS GIVING SCHECK.
           MOVE SCHECK TO P-VON.
           MOVE R-BIS TO P-BIS.
           PERFORM EINREIHEN THRU EINGEREIHT.
           MOVE MERK-I TO I.
       AUFGEHOBEN.
           EXIT.
      *    LAEUFT DER ABEND NOCH EINMAL, SIND STUECKE DOPPELT DA
       DOPPELT.
           ADD 1 I GIVING P.
           PERFORM DOPPELT-2 VARYING P FROM P BY 1
               UNTIL P GREATER N-S OR S-KONTO (P) NOT = S-KONTO (I).
       DOPPELT-2.
           IF SP (P) = SP (I) MOVE 'X' TO S-ART (P).
       ZUSAMMEN.
           MOVE 0 TO HOCH.
           PERFORM RUECKEN VARYING I FROM 1 BY 1 UNTIL I GREATER N-S.
           MOVE HOCH TO N-S.
       RUECKEN.
           IF S-ART (I) NOT = 'X'
               ADD 1 TO HOCH
               IF HOCH NOT = I MOVE SP (I) TO SP (HOCH).
      *    AN DIE RICHTIGE STELLE, HINTER DIE DESSELBEN KONTOS
       EINREIHEN.
           IF N-S = 1000 DISPLAY '*** ZU VIELE SPERREN' GO TO FALSCH.
      *    LAEUFT DER ABEND NOCH EINMAL, STEHT SIE SCHON DA
           PERFORM NICHTS VARYING I FROM 1 BY 1 UNTIL I GREATER N-S
               OR (S-KONTO (I) = P-KONTO AND S-ART (I) = P-ART AND
               S-VON (I) = P-VON AND S-BIS (I) = P-BIS AND
               S-AB (I) = P-AB AND S-ENDE (I) = P-ENDE).
           IF I NOT GREATER N-S GO TO EINGEREIHT.
           MOVE N-S TO I.
       NACH-HINTEN.
           IF I GREATER 0
               IF S-KONTO (I) GREATER P-KONTO
                   ADD 1 I GIVING HOCH
                   MOVE SP (I) TO SP (HOCH)
                   SUBTRACT 1 FROM I
                   GO TO NACH-HINTEN.
           ADD 1 TO I.
           ADD 1 TO N-S.
           MOVE P-KONTO TO S-KONTO (I).
           MOVE P-ART TO S-ART (I).
           MOVE P-VON TO S-VON (I).
           MOVE P-BIS TO S-BIS (I).
           MOVE P-AB TO S-AB (I).
           MOVE P-ENDE TO S-ENDE (I).
       EINGEREIHT.
           EXIT.
       NICHTS.
           EXIT.
       FERTIG.
           WRITE KSATZ FROM RESTKARTE.
           PERFORM DOPPELT VARYING I FROM 1 BY 1 UNTIL I GREATER N-S.
           PERFORM ZUSAMMEN.
           CLOSE JOURNAL GIROAUF SPARKAR ARCHIV.
           OPEN OUTPUT SPERNEU LISTE.
           PERFORM SPERRE-SCHREIBEN VARYING I FROM 1 BY 1
               UNTIL I GREATER N-S.
           MOVE T-TT TO H-TT. MOVE T-MM TO H-MM. MOVE T-JJ TO H-JJ.
           WRITE LZEILE FROM KOPF.
           WRITE LZEILE FROM TITEL.
           PERFORM PLATZ-DRUCKEN VARYING P FROM 1 BY 1
               UNTIL P GREATER 50.
           CLOSE SPERNEU LISTE TAGK.
           MOVE N TO A-N.
           DISPLAY 'KASSENJOURNAL ' T-TAG ' ZEILEN ' A-N.
           MOVE N-GIRO TO A-N. MOVE G-EIN TO A-1. MOVE G-AUS TO A-2.
           DISPLAY 'GIROKONTEN    ' A-N ' EIN ' A-1 ' AUS ' A-2.
           MOVE N-SPAR TO A-N. MOVE S-EIN TO A-1. MOVE S-AUS TO A-2.
           DISPLAY 'SPARKONTEN    ' A-N ' EIN ' A-1 ' AUS ' A-2.
           MOVE N-SPERR TO A-N.
           DISPLAY 'AUFTRAEGE ZU SPERREN ' A-N.
           MOVE N-WEG TO A-N.
           DISPLAY 'ABGELAUFENE SPERREN  ' A-N.
           MOVE N-S TO A-N.
           DISPLAY 'SPERREN HEUTE ABEND  ' A-N.
           STOP RUN.
       SPERRE-SCHREIBEN.
           MOVE S-KONTO (I) TO P-KONTO.
           MOVE S-ART (I) TO P-ART.
           MOVE S-VON (I) TO P-VON.
           MOVE S-BIS (I) TO P-BIS.
           MOVE S-AB (I) TO P-AB.
           MOVE S-ENDE (I) TO P-ENDE.
           WRITE SNEU FROM SPERRE.
       PLATZ-NULL.
           MOVE 0 TO L-EIN (P) L-AUS (P) L-N (P).
       PLATZ-DRUCKEN.
           IF L-N (P) GREATER 0
               MOVE P TO Q-PLATZ
               MOVE L-N (P) TO Q-N
               MOVE L-EIN (P) TO Q-EIN
               MOVE L-AUS (P) TO Q-AUS
               SUBTRACT L-AUS (P) FROM L-EIN (P) GIVING SOLL
               MOVE SOLL TO Q-DIFF
               WRITE LZEILE FROM PLATZZEILE.
       KEIN-TAG.
           DISPLAY '*** DIE TAGESKARTE FEHLT'.
       FALSCH.
           DISPLAY '*** NICHTS UEBERNOMMEN'.
           MOVE 16 TO RETURN-CODE.
           STOP RUN.
