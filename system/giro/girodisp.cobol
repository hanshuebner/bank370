       IDENTIFICATION DIVISION.
       PROGRAM-ID. GIRODISP.
       REMARKS. ZWEITER SCHRITT. ENTSCHEIDET FUER JEDES KONTO DER REIHE
                NACH, WAS BEZAHLT WIRD, UND SCHREIBT DIE BUCHUNGEN
                BEIDER SEITEN. AENDERT KEIN KONTO. GUTSCHRIFTEN VON
                ANDEREN KUNDEN ZAEHLEN FUER DIE DECKUNG ERST AM
                NAECHSTEN TAG.
                SPERREN (ENTSCHEIDUNG 64): KARTEN NACH KONTO SORTIERT.
                S SCHECKNUMMERN VON BIS, D KEINE BELASTUNG, K GANZES
                KONTO. WAS FREIGEGEBEN IST (T-FREI), GEHT IMMER.
                EIN GARANTIERTER EC-SCHECK GEHT TROTZ D.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
       SPECIAL-NAMES.
           DECIMAL-POINT IS COMMA.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT TEIL    ASSIGN TO UT-S-TEIL.
           SELECT BUCHUNG ASSIGN TO UT-S-BUCHUNG.
           SELECT OFFEN   ASSIGN TO UT-S-OFFEN.
           SELECT SPERRE  ASSIGN TO UT-S-SPERRE.
       DATA DIVISION.
       FILE SECTION.
       FD  TEIL    LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS TSATZ.
       01  TSATZ.
           02  T-KONTO         PICTURE X(8).
           02  T-STUFE         PICTURE X.
           02  T-BELEG         PICTURE 9(8).
           02  T-ART           PICTURE XX.
           02  T-GEGEN         PICTURE X(8).
           02  T-BETRAG        PICTURE 9(9)V99.
           02  T-FREI          PICTURE X.
           02  T-SNR           PICTURE X(8).
           02  FILLER          PICTURE X(33).
       FD  SPERRE  LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS PSATZ.
       01  PSATZ.
           02  P-KONTO         PICTURE X(8).
           02  P-ART           PICTURE X.
           02  P-VON           PICTURE X(8).
           02  P-BIS           PICTURE X(8).
           02  FILLER          PICTURE X(55).
       FD  BUCHUNG LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS BUCHUNG-AUS.
       01  BUCHUNG-AUS          PICTURE X(80).
       FD  OFFEN   LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS OSATZ.
      *    NICHT BEZAHLT. GRUND: D KEINE DECKUNG, K KONTO UNBEKANNT,
      *    S KONTO GESPERRT, E EMPFAENGER GESPERRT, V SCHECK GESPERRT.
      *    UNBEKANNTE EMPFAENGER WERDEN ERST BEIM BUCHEN GEFUNDEN
       01  OSATZ.
           02  O-STELLE        PICTURE XX.
           02  O-GRUND         PICTURE X.
           02  O-REST          PICTURE X(77).
       WORKING-STORAGE SECTION.
       77  WAS                 PICTURE X(8).
       77  ZUSTAND             PICTURE 9 VALUE 0.
       77  TEIL-ENDE           PICTURE X VALUE 'N'.
       77  SALDO               PICTURE S9(11)V99 COMPUTATIONAL-3.
       77  N-JA                PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-NEIN              PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-FREMD             PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  S-NEIN              PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  A-N                 PICTURE ZZZ.ZZ9.
       77  N-SPERREN           PICTURE S9(4) COMPUTATIONAL VALUE 0.
       77  N-VOLL              PICTURE S9(4) COMPUTATIONAL VALUE 0.
       77  I                   PICTURE S9(4) COMPUTATIONAL VALUE 1.
       77  J                   PICTURE S9(4) COMPUTATIONAL VALUE 1.
       77  SP-KONTO            PICTURE X(8) VALUE LOW-VALUES.
       77  SP-ART              PICTURE X VALUE SPACE.
       77  SP-SCHECK           PICTURE X VALUE SPACE.
       77  GRUND               PICTURE X.
       77  SPERR-ENDE          PICTURE X VALUE 'N'.
       77  N-S                 PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-E                 PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-V                 PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       01  SPERR-TAFEL.
           02  SPERR OCCURS 1000 TIMES.
               03  S-KONTO     PICTURE X(8).
               03  S-ART       PICTURE X.
               03  S-VON       PICTURE X(8).
               03  S-BIS       PICTURE X(8).
       01  VOLL-TAFEL.
           02  VOLL-KONTO      PICTURE X(8) OCCURS 200 TIMES.
       77  A-S                 PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
      *    NACH DEM SCHREIBEN GEHOERT DER PUFFER NICHT MEHR UNS, DARUM
      *    WIRD DER SATZ HIER AUFGEBAUT
       01  BSATZ.
           02  B-KONTO         PICTURE X(8).
           02  B-STUFE         PICTURE X.
           02  B-BELEG         PICTURE 9(8).
           02  B-ART           PICTURE XX.
           02  B-GEGEN         PICTURE X(8).
           02  B-BETRAG        PICTURE S9(9)V99.
           02  FILLER          PICTURE X(42).
           COPY GIROKTO.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT TEIL SPERRE OUTPUT BUCHUNG OFFEN.
           PERFORM SPERRE-LESEN THRU SPERRE-GELESEN
               UNTIL SPERR-ENDE = 'J'.
           CLOSE SPERRE.
           MOVE 'AUF' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           MOVE 'LIES' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           MOVE K-SALDO TO SALDO.
           READ TEIL AT END GO TO SCHLUSS.
       ABGLEICH.
           IF ZUSTAND = 1 GO TO UNBEKANNT.
           IF T-KONTO LESS K-NUMMER GO TO UNBEKANNT.
           IF T-KONTO = K-NUMMER GO TO ENTSCHEIDEN.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           MOVE K-SALDO TO SALDO.
           GO TO ABGLEICH.
       UNBEKANNT.
           ADD 1 TO N-FREMD.
           MOVE '00' TO O-STELLE.
           MOVE 'K' TO O-GRUND.
           GO TO NICHT-BEZAHLT.
       ENTSCHEIDEN.
           IF K-STATUS = 'G' GO TO UNBEKANNT.
           IF T-KONTO NOT = SP-KONTO
               MOVE T-KONTO TO SP-KONTO
               MOVE SPACE TO SP-ART SP-SCHECK
               PERFORM WEITER UNTIL I GREATER N-SPERREN
                   OR S-KONTO (I) NOT LESS T-KONTO
               PERFORM MERKEN VARYING J FROM I BY 1
                   UNTIL J GREATER N-SPERREN
                   OR S-KONTO (J) NOT = T-KONTO.
           IF T-FREI = 'F' GO TO DECKUNG.
           MOVE SPACE TO GRUND.
           IF SP-SCHECK = 'J' AND T-SNR NOT = SPACES
               PERFORM SCHECK-PRUEFEN VARYING J FROM I BY 1
                   UNTIL J GREATER N-SPERREN
                   OR S-KONTO (J) NOT = T-KONTO.
           IF T-GEGEN NOT = SPACES AND N-VOLL GREATER 0
               PERFORM GEGEN-PRUEFEN VARYING J FROM 1 BY 1
                   UNTIL J GREATER N-VOLL.
           IF SP-ART = 'K' MOVE 'S' TO GRUND.
           IF SP-ART = 'D' AND T-STUFE = '3' MOVE 'S' TO GRUND.
           IF SP-ART = 'D' AND T-STUFE = '2' AND T-ART NOT = '11'
               MOVE 'S' TO GRUND.
           IF GRUND = SPACE GO TO DECKUNG.
           IF GRUND = 'S' ADD 1 TO N-S.
           IF GRUND = 'E' ADD 1 TO N-E.
           IF GRUND = 'V' ADD 1 TO N-V.
           MOVE K-STELLE TO O-STELLE.
           MOVE GRUND TO O-GRUND.
           GO TO NICHT-BEZAHLT.
       WEITER.
           ADD 1 TO I.
       MERKEN.
           IF S-ART (J) = 'S' MOVE 'J' TO SP-SCHECK.
           IF S-ART (J) = 'K' MOVE 'K' TO SP-ART.
           IF S-ART (J) = 'D' AND SP-ART = SPACE MOVE 'D' TO SP-ART.
       SCHECK-PRUEFEN.
           IF S-ART (J) = 'S' AND T-SNR NOT LESS S-VON (J)
               AND T-SNR NOT GREATER S-BIS (J) MOVE 'V' TO GRUND.
       GEGEN-PRUEFEN.
           IF VOLL-KONTO (J) = T-GEGEN MOVE 'E' TO GRUND.
       SPERRE-LESEN.
           READ SPERRE AT END MOVE 'J' TO SPERR-ENDE
               GO TO SPERRE-GELESEN.
           IF N-SPERREN = 1000 OR N-VOLL = 200
               DISPLAY '*** ZU VIELE SPERREN'
               MOVE 16 TO RETURN-CODE
               STOP RUN.
           IF N-SPERREN GREATER 0
               IF P-KONTO LESS S-KONTO (N-SPERREN)
                   DISPLAY '*** SPERREN NICHT SORTIERT ' P-KONTO
                   MOVE 16 TO RETURN-CODE
                   STOP RUN.
           IF P-ART NOT = 'S' AND P-ART NOT = 'D' AND P-ART NOT = 'K'
               DISPLAY '*** SPERRE UNBEKANNTER ART ' P-KONTO ' ' P-ART
               MOVE 16 TO RETURN-CODE
               STOP RUN.
           ADD 1 TO N-SPERREN.
           MOVE P-KONTO TO S-KONTO (N-SPERREN).
           MOVE P-ART TO S-ART (N-SPERREN).
           MOVE P-VON TO S-VON (N-SPERREN).
           MOVE P-BIS TO S-BIS (N-SPERREN).
           IF P-ART = 'K' ADD 1 TO N-VOLL
               MOVE P-KONTO TO VOLL-KONTO (N-VOLL).
       SPERRE-GELESEN.
           EXIT.
       DECKUNG.
           IF T-STUFE = '1' ADD T-BETRAG TO SALDO
               GO TO BEZAHLEN.
           IF T-STUFE = '3' AND SALDO - T-BETRAG LESS 0 - K-LIMIT
               MOVE K-STELLE TO O-STELLE
               MOVE 'D' TO O-GRUND
               GO TO NICHT-BEZAHLT.
           SUBTRACT T-BETRAG FROM SALDO.
       BEZAHLEN.
           ADD 1 TO N-JA.
           MOVE SPACES TO BSATZ.
           MOVE T-KONTO TO B-KONTO.
           MOVE T-STUFE TO B-STUFE.
           MOVE T-BELEG TO B-BELEG.
           MOVE T-ART TO B-ART.
           MOVE T-GEGEN TO B-GEGEN.
           IF T-STUFE = '1' MOVE T-BETRAG TO B-BETRAG
           ELSE COMPUTE B-BETRAG = 0 - T-BETRAG.
           WRITE BUCHUNG-AUS FROM BSATZ.
           IF T-STUFE = '1' OR T-GEGEN = SPACES GO TO NAECHSTER.
           MOVE T-GEGEN TO B-KONTO.
           MOVE T-KONTO TO B-GEGEN.
           MOVE '4' TO B-STUFE.
           MOVE T-BETRAG TO B-BETRAG.
           WRITE BUCHUNG-AUS FROM BSATZ.
           GO TO NAECHSTER.
       NICHT-BEZAHLT.
           ADD 1 TO N-NEIN.
           ADD T-BETRAG TO S-NEIN.
           MOVE TSATZ TO O-REST.
           WRITE OSATZ.
       NAECHSTER.
           READ TEIL AT END GO TO SCHLUSS.
           GO TO ABGLEICH.
       SCHLUSS.
           MOVE 'ZU' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           CLOSE TEIL BUCHUNG OFFEN.
           MOVE N-JA TO A-N.
           DISPLAY 'BEZAHLT          ' A-N.
           MOVE N-NEIN TO A-N.
           MOVE S-NEIN TO A-S.
           DISPLAY 'NICHT BEZAHLT    ' A-N A-S.
           MOVE N-FREMD TO A-N.
           DISPLAY 'KONTO UNBEKANNT  ' A-N.
           MOVE N-SPERREN TO A-N.
           DISPLAY 'SPERREN          ' A-N.
           MOVE N-S TO A-N.
           DISPLAY 'KONTO GESPERRT   ' A-N.
           MOVE N-E TO A-N.
           DISPLAY 'EMPF. GESPERRT   ' A-N.
           MOVE N-V TO A-N.
           DISPLAY 'SCHECK GESPERRT  ' A-N.
           STOP RUN.
