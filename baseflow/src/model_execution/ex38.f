C MEMBER EX38
C  (from old member FCEX38)
C
      SUBROUTINE EX38(PO,CO,BFR,BF)
C.......................................
C     THIS IS THE EXECUTION SUBROUTINE FOR THE BASEFLOW OPERATION.
C.......................................
C     WRITTEN BY ERIC ANDERSON--HRL  MARCH 1987
C.......................................
      DIMENSION PO(1),CO(1),BFR(1),BF(1)
      DIMENSION SNAME(2),UCODE(2),CT(2)
C
C     COMMON BLOCKS
C     INCLUDE 'common/fdbug'
C     INCLUDE 'common/fengmt'
C     INCLUDE 'common/ionum'
C     INCLUDE 'common/mod138'
C     INCLUDE 'common/mod102'
C     INCLUDE 'common/fctime'
C     INCLUDE 'common/fcary'

      INCLUDE 'flogm'
      INCLUDE 'fctime'
      INCLUDE 'fcary'
C     INCLUDE 'mod138'
C     INCLUDE 'mod102'
  
      COMMON /MOD102/ NDT02,IDT02(5),VAL02(5)
      COMMON /MOD138/ MXDT38,NDT38,IDT38(31),VAL38(31)

C
C    ================================= RCS keyword statements ==========
      CHARACTER*68     RCSKW1,RCSKW2
      DATA             RCSKW1,RCSKW2 /                                 '
     .$Source: /fs/hseb/ob72/rfc/ofs/src/fcst_ex/RCS/ex38.f,v $
     . $',                                                             '
     .$Id: ex38.f,v 1.1 1995/09/17 18:57:11 dws Exp $
     . $' /
C    ===================================================================
C
C
C     DATA STATEMENTS
      DATA SNAME/4HEX38,4H    /
      DATA UCODE/3HCFS,3HCMS/
C
C.......................................
C     TRACE LEVEL=1,DEBUG FLAG=IBUG
C     CALL FPRBUG(SNAME,1,38,IBUG)
C
      WRITE(MESSAGESTRING,*)'HERE INIT CARRAY=', CO(1)
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
C.......................................
C     CONTROL VARIABLES AND INITIAL VALUES.
      IDT=PO(6)
      DTQ=IDT
      P=DTQ/24.
      IOPT=PO(9)
      IC=1
      IM38=1
      IM02=1
      NCO=PO(12)
  
C
C.......................................
C     INITIAL DEBUG--PRINT PO AND CO.
      IF (FEWSDEBUG.LT.1) GO TO 100
      NPO=PO(11)
      WRITE(MESSAGESTRING,900) NPO,NCO
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
 900  FORMAT(1H0,'BASEFLOW DEBUG--PO AND CO CONTENTS--NPO=',I3,3X,'NCO='
     $,I3)

CVR   WE SKIP PRINTING PARRAY CORRECTLY SINCE ITS SHOWN IN PIN ROUTINE
CVR   WRITE(IODBUG,901) (PO(I), I=1, NPO)
 901  FORMAT(1H0,15F8.2)
CVR   WRITE(IODBUG,902) (PO(I), I=1, NPO)
 902  FORMAT(1H0,15(4X,A4))

      IF (NCO .EQ. 0) GO TO 100

      WRITE(MESSAGESTRING,*)'HERE CARRAY=', CO(1)
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
CVR   WRITE(IODBUG,901) (CO(I), I=1, NCO)
      WRITE(FORMATSTR,*) '%8.2f'
      call logonedimensionarrayfromfortran(DEBUG_LEVEL, NULLLINE,
     +  1, 15, FORMATSTR, 1, NCO, 1, CO)

      WRITE(MESSAGESTRING,903) IOPT,NDT02,NDT38
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
 903  FORMAT(1H0,'MOD VALUES AND RECESSION TIME SERIES--IOPT=',I2,5X,'ND
     $T02=',I2,5X,'NDT38=',I2)

      IF(NDT02.GT.0) THEN
      WRITE(MESSAGESTRING,*) 'NDT02 VALUES--'
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
CVR   WRITE(IODBUG,904) (IDT02(I),VAL02(I),I=1,NDT02)
      MAXNUMCANPRINT=(MAX_NUMBER_OF_LINES)*4
      IF( MAXNUMCANPRINT.GT.NDT02) THEN
          WRITE(MESSAGESTRING, *)'WARNING: Number of values for debug
     +    output exceeded the maximum allowed. Only the maximum allowed
     +    will be printed.To see more increase MAX_NUMBER_OF_LINES in 
     +    the flogm common block'

          call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
          WRITE(MESSAGESTRING,904)(IDT02(I),VAL02(I),I=1,MAXNUMCANPRINT)
      ELSE
          WRITE(MESSAGESTRING,904) (IDT02(I),VAL02(I),I=1,NDT02)
      ENDIF
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
      ENDIF

 904  FORMAT(1H0,5(I10,F10.3))

      IF (IOPT .EQ. 1) GO TO 100

      IF (NDT38 .GT. 0) THEN
      WRITE(MESSAGESTRING,*) 'NDT38 VALUES--'
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
CVR   WRITE(IODBUG,904) (IDT38(I),VAL38(I),I=1,NDT38)
      MAXNUMCANPRINT=(MAX_NUMBER_OF_LINES)*4
      IF( MAXNUMCANPRINT.GT.NDT38) THEN
          WRITE(MESSAGESTRING, *)'WARNING: Number of values for debug
     +    output exceeded the maximum allowed. Only the maximum allowed
     +    will be printed.To see more increase MAX_NUMBER_OF_LINES in 
     +    the flogm common block'

          call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
          WRITE(MESSAGESTRING,904)(IDT38(I),VAL38(I),I=1,MAXNUMCANPRINT)
      ELSE
          WRITE(MESSAGESTRING,904) (IDT38(I),VAL38(I),I=1,NDT38)
      ENDIF
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
      ENDIF

      I1=1
      I2=(LDA-IDADAT)+1

      WRITE(MESSAGESTRING,*) 'BFR TIME SERIES VALUES--'
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
CVR   WRITE(IODBUG,901) (BFR(I), I=I1, I2)
      WRITE(FORMATSTR,*) '%8.2f'
      call logonedimensionarrayfromfortran(DEBUG_LEVEL, NULLLINE,
     +  1, 15, FORMATSTR, I1, I2, 1, BFR)
C
C...............................................
C     GET INITIAL BASEFLOW COMPONENTS.
 100  CBF=PO(8)
      VBF=0.0
      IF (IOPT .EQ. 0) GO TO 190
      VBF=CO(1)-CBF
      IF(VBF.GE.0.0) GO TO 120
      VBF=0.0
      CBFX=CBF
      TBFX=CO(1)
      IF (METRIC .EQ. 1) GO TO 110
      XCFS=1.0/0.028317
      CBFX=CBFX*XCFS
      TBFX=TBFX*XCFS
 110  WRITE(MESSAGESTRING,905) CBFX,UCODE(METRIC+1),TBFX,UCODE(METRIC+1)
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
 905  FORMAT(1H0,10X,'**WARNING** CONSTANT BASEFLOW(',F8.1,1X,A3,') IS G
     $REATER THAN TOTAL BASEFLOW(',F8.1,1X,A3,').'/16X,'VARIABLE BASEFLO
     $W COMPONENT IS SET TO ZERO.')
C
C........................................
C     GET INITIAL RECESSION COEFFICIENT.
 120  IF(IOPT.NE.1) GO TO 130
      R=PO(18)
      GO TO 140
 130  R=CO(2)
C
C........................................
C     CHECK FOR VARIABLE BASEFLOW MOD CHANGE AT START OF RUN
 140  IF (NDT02 .LT. IM02) GO TO 190
      IH=(IDA-1)*24+IHR-IDT
      I1=IH-(IDT-1)/2
      I2=IH+IDT/2
      IF((IDT02(IM02).LT.I1) .OR. (IDT02(IM02).GT.I2)) GO TO 190
      VBF=VAL02(IM02)
      IM02=IM02+1
C
C........................................
C     SET INITIAL LOOP VARIABLES.

 190  KDA=IDA
      KHR=IHR
CVR   LBF=(KDA-IDADAT)*(24/IDT)+(KHR/IDT)
      LBF=1
      IF(IOPT .NE. 2) GO TO 200
CVR   LBFR=(KDA-IDADAT)+1
      LBFR=1
C
C........................................
C........................................
C     BEGIN DAILY LOOP
 200  IF(IOPT .EQ. 0) GO TO 250
      IF(IOPT .EQ. 1) GO TO 220
C     GET RECESSION COEFFICIENT FOR THE DAY.
C        FIRST CHECK FOR MOD CHANGE
      IF(NDT38 .LT. IM38) GO TO 210
      I2=KDA*24
      I1=I2-23
      IF((IDT38(IM38) .LT. I1).OR.(IDT38(IM38) .GT. I2)) GO TO 210
      BFR(LBFR)=VAL38(IM38)
      IM38=IM38+1
      R=BFR(LBFR)
      GO TO 220
210   BFR(LBFR)=R
C     COMPUTE TIME INTERVAL RECESSION
 220  RDT=R**P
C
C........................................
C     BEGIN TIME INTERVAL LOOP
 250  IF(IOPT.EQ.0) GO TO 270
C     GET VARIABLE BASEFLOW--FROM MOD OR BY RECESSING PREVIOUS VALUE
      IF(NDT02.LT.IM02) GO TO 260
      IH=(KDA-1)*24+KHR
      I1=IH-(IDT-1)/2
      I2=IH+IDT/2
      IF((IDT02(IM02).LT.I1).OR.(IDT02(IM02).GT.I2)) GO TO 260
      VBF=VAL02(IM02)
      IM02=IM02+1
      GO TO 270
 260  VBF=VBF*RDT
C     COMPUTE TOTAL BASEFLOW
 270  BF(LBF)=CBF+VBF
C
C........................................
C     CHECK FOR SAVING CARRYOVER
      IF(IOPT.EQ.0) GO TO 290
      IF(IFILLC.EQ.0) GO TO 290
      IF(NCSTOR.EQ.0) GO TO 290
      IF(IC.GT.NCSTOR) GO TO 290
CVR   IF((KDA.EQ.ICDAY(IC)).AND.(KHR.EQ.ICHOUR(IC))) GO TO 280
      GO TO 290
C     SAVE CARRYOVER
C280  CT(1)=BF(LBF)
CVR   IF(IOPT.EQ.1) GO TO 285
C     CT(2)=R
C285  CALL FCWTCO(KDA,KHR,CT,NCO)
C     IC=IC+1
      IF(FEWSDEBUG.GE.1) GO TO 290
      WRITE(MESSAGESTRING,906) KDA,KHR
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
 906  FORMAT(1H0,'BASEFLOW CARRYOVER FOR DAY=',I6,3X,'HOUR=',I2)
CVR   WRITE(IODBUG,901)(CT(I),I=1,NCO)
      WRITE(FORMATSTR,*) '%8.2f'
      call logonedimensionarrayfromfortran(DEBUG_LEVEL, NULLLINE,
     +  1, 15, FORMATSTR, 1, NCO, 1, CT)

C
C........................................
C     CHECK FOR END OF RUN--IF NOT, GO BACK TO PROPER PLACE
      
 290  IF((KDA.EQ.LDA).AND.(KHR.EQ.LHR)) GO TO 300
      KHR=KHR+IDT
      LBF=LBF+1
      IF(KHR.LE.24) GO TO 250
      KDA=KDA+1
      KHR=IDT
      LBFR=LBFR+1
      GO TO 200
C
C........................................
C........................................
C     END OF RUN PERIOD--UPDATE CO IF REQUESTED.
 300  IF (IOPT.EQ.0) GO TO 350
      IF(IFILLC.EQ.0) GO TO 350
      CO(1)=BF(LBF)
      IF(IOPT.EQ.1) GO TO 350
      CO(2)=R
C
C........................................
C     CHECK FOR DEBUG PRINTOUT OF RESULTS.
 350  IF(FEWSDEBUG.LT.1) GO TO 390
      WRITE(MESSAGESTRING,907)
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
 907  FORMAT(1H0,'BASEFLOW RESULTS')
      I1=1
      I2=(LDA-IDADAT)*(24/IDT)+(LHR-IHR)/IDT +1
      WRITE(MESSAGESTRING,*)'BF VALUES'
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
CVR   WRITE (IODBUG,909) (BF(I),I=I1,I2)
      WRITE(FORMATSTR,*) '%10.3f'
      call logonedimensionarrayfromfortran(DEBUG_LEVEL, NULLLINE,
     +  1, 12, FORMATSTR, I1, I2, 1, BF)
909   FORMAT (1H0,12F10.3)
      IF (IOPT.EQ.0) GO TO 390
      WRITE(MESSAGESTRING,*)'CARRAY VALUES'
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
CVR   WRITE(IODBUG,901)(CO(I),I=1,NCO)
      WRITE(FORMATSTR,*) '%8.2f'
      call logonedimensionarrayfromfortran(DEBUG_LEVEL, NULLLINE,
     +  1, 15, FORMATSTR, 1, NCO, 1, CO)

      IF(IOPT.EQ.1) GO TO 390
      I1=1
      I2=(LDA-IDADAT)+1
      WRITE(MESSAGESTRING,*)'BFR VALUES'
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
CVR   WRITE(IODBUG,901)(BFR(I),I=I1,I2)
      WRITE(FORMATSTR,*) '%8.2f'
      call logonedimensionarrayfromfortran(DEBUG_LEVEL, NULLLINE,
     +  1, 15, FORMATSTR, I1, I2, 1, BFR)
C
C........................................
C     COMPLETE PROCESSING
 390  IF(ITRACE.GE.1) THEN
      WRITE(MESSAGESTRING,908)
      call logfromfortran(DEBUG_LEVEL, MESSAGESTRING)
      ENDIF
 908  FORMAT(1H0,'EXIT FCEX38')
      RETURN
      END
