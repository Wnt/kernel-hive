* TUB - a program's pictures on the two tubes of the console.
*
* A central program calls it with the address of its table in the low 18 bits of RA+1:
*   word 0   any bit of the first 12 set: give the console back and end
*   word 1   written here: 12 bits of pictures drawn so far, 36 zero, 12 of the last key
*   word 2.. what to draw: 12 bits of the console's function (7000 characters on the left
*            tube, 7010 dots, 7100 and 7110 on the right), 12 bits of length in words,
*            12 zero, 24 bits of address. A zero function ends the table.
* The system display lets go of the console while another control point has it (60134400, 8-8).
CH      EQU 10
N       EQU 20
CMD     EQU 21
PLACE   EQU 22
KEY     EQU 24
SHOWN   EQU 25
T       EQU 30
S       EQU 40
RA      EQU 60
CP      EQU 74
BUF     EQU 1300
        LDD 75
        CRD 50
        LDD 51
        LPN 7
        SHN 7
        STD CP
        STD 12
        LDN 10
        STD 11
        LDN 33          * equipment 10 for this control point
        RJM 761
        LDN CH          * the channel is ours when the system display has dropped it
        RJM 741
        LDN 0
        STD KEY
        STD SHOWN
FRAME   LDN 17          * the monitor may move the job now
        RJM 761
        LDD CP
        ADN 20
        CRD T
        LDD T+3
        STD RA
        LDD T+1         * dropped by the operator
        NJN GONE
        LDN 0
        RJM ADDR
        CRD T
        LDD T
        ZJN GOON
GONE    LJM END
GOON    LDC 7020        * the keyboard
        FAN CH
        ACN CH
        IAN CH
        DCN CH
        ZJN NOKEY
        LMN 53          * the erase key is for the system display
        ZJN NOKEY
        LMN 53
        STD KEY
NOKEY   AOD SHOWN
        STD S
        LDN 0
        STD S+1
        STD S+2
        STD S+3
        LDD KEY
        STD S+4
        LDN 1
        RJM ADDR
        CWD S
        LDN 2
        STD PLACE
        UJN PART
AGAIN   LJM FRAME
PART    LDD PLACE
        RJM ADDR
        CRD T
        AOD PLACE
        LDD T
        ZJN AGAIN
        FAN CH
        ACN CH
PIECE   LDD T+1         * no more than 640 words at a time
        NJN MORE
        LJM DONE
MORE    ADC 776577      * minus 1200
        MJN SMALL
        STD T+1
        LDC 1200
        UJN READ
SMALL   LDD T+1
        STD N
        LDN 0
        STD T+1
        LDD N
READ    STD N
        LDD T+3
        SHN 6
        ADD RA
        SHN 6
        ADD T+4
        CRM BUF,N
        LDD N
        RAD T+4
        SHN 63          * the carry out of twelve bits
        LPN 1
        RAD T+3
        LDD N
        SHN 2
        ADD N
        OAM BUF,CH
        LJM PIECE
DONE    FJM DONE,CH
        DCN CH
        LJM PART
END     LDN CH
        RJM 751
        LDN 10
        STD 11
        LDN 23
        RJM 761
        LDD CP          * no equipment waits for this job
        ADN 22
        CRD T
        LDN 0
        STD T+4
        LDD CP
        ADN 22
        CWD T
        LDN 21
        RJM 761
        LDN 12
        RJM 761
        LJM 100
* A = place in the table -> A = absolute address
BACK    CON 100         * a jump to where the caller left its address
ADDR    CON 0
        STD 1
        LDD 53
        LPN 77
        SHN 6
        ADD RA
        SHN 6
        ADD 54
        ADD 1
        LJM BACK
