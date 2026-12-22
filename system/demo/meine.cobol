       IDENTIFICATION DIVISION.
       PROGRAM-ID. MEINE.
       REMARKS. VORFUEHRUNG. ZEIGT AUS DER BUCHUNGSLISTE DIE POSTEN,
                DIE AM BILDSCHIRM EINGEGEBEN WURDEN (BELEG 9.....).
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-360.
       OBJECT-COMPUTER. IBM-360.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT LISTE  ASSIGN TO UT-S-LISTE.
       DATA DIVISION.
       FILE SECTION.
       FD  LISTE   LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS EIN.
       01  EIN.
           02  FILLER          PICTURE X.
           02  E-NUMMER        PICTURE X(8).
           02  FILLER          PICTURE X(10).
           02  E-BELEG.
               03  E-ERSTE     PICTURE X.
               03  FILLER      PICTURE X(7).
           02  FILLER          PICTURE X(8).
           02  E-EIN           PICTURE X(17).
           02  FILLER          PICTURE X.
           02  E-AUS           PICTURE X(17).
           02  FILLER          PICTURE X.
           02  E-SALDO         PICTURE X(17).
           02  FILLER          PICTURE X.
           02  E-TEXT          PICTURE X(44).
       WORKING-STORAGE SECTION.
       77  ANZAHL          PICTURE S9(4) COMPUTATIONAL VALUE ZERO.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT LISTE.
           DISPLAY ' '.
           DISPLAY 'IHRE BUCHUNGEN'.
       LESEN.
           READ LISTE AT END GO TO ENDE.
           IF E-NUMMER NOT NUMERIC OR E-ERSTE NOT = '9'
               GO TO LESEN.
           ADD 1 TO ANZAHL.
           DISPLAY 'BELEG ' E-BELEG 'KONTO ' E-NUMMER '  ' E-TEXT.
           DISPLAY '   EIN ' E-EIN ' AUS ' E-AUS.
           DISPLAY '   NEUER SALDO ' E-SALDO.
           GO TO LESEN.
       ENDE.
           IF ANZAHL = ZERO DISPLAY 'KEINE'.
           CLOSE LISTE.
           STOP RUN.
