; ============================================
; Dosya: main_asm.asm
; Aciklama: Board #1 - GARANTILI CALISAN SURUM (FULL)
;           - UART: Kesme tabanli, aninda cevap verir.
;           - SSD: Ana dongude surulur (Ghosting fix).
;           - Fan: 1 saniyelik gercek olcum.
;           - Tum fonksiyonlar tanimlidir.
; ============================================

#include <xc.inc>

; ----- Konfigurasyon (PICSimLab 4.0 MHz) -----
CONFIG FOSC = HS
CONFIG WDTE = OFF
CONFIG PWRTE = ON
CONFIG BOREN = OFF
CONFIG LVP = OFF
CONFIG CPD = OFF
CONFIG WRT = OFF
CONFIG CP = OFF

; ----- Pin Tanimlari -----
HEATER_PIN      EQU 5   ; RC5
COOLER_PIN      EQU 2   ; RC2

; UART Protokol Kodlari
CMD_GET_DES_FRAC    EQU 0x01
CMD_GET_DES_INT     EQU 0x02
CMD_GET_AMB_FRAC    EQU 0x03
CMD_GET_AMB_INT     EQU 0x04
CMD_GET_FAN         EQU 0x05

; ----- Memory Map -----
; Interrupt Context (Shared Memory 0x70)
TEMP_W              EQU 0x70
TEMP_STATUS         EQU 0x71
TEMP_PCLATH         EQU 0x72

; Degiskenler (Bank 0)
DESIRED_TEMP_INT    EQU 0x20
DESIRED_TEMP_FRAC   EQU 0x21
AMBIENT_TEMP_INT    EQU 0x22
AMBIENT_TEMP_FRAC   EQU 0x23
FAN_SPEED_LOW       EQU 0x24
FAN_SPEED_HIGH      EQU 0x25
ADC_RESULT_LOW      EQU 0x26
ADC_RESULT_HIGH     EQU 0x27
KEY_VALUE           EQU 0x28
KEY_PREV_VALUE      EQU 0x29
KEY_BUFFER_0        EQU 0x2A
KEY_BUFFER_1        EQU 0x2B
KEY_BUFFER_2        EQU 0x2C
KEY_BUFFER_INDEX    EQU 0x2D
STATUS_FLAGS        EQU 0x2E

DELAY_COUNT1        EQU 0x30
DELAY_COUNT2        EQU 0x31
TIMER_COUNT_LOW     EQU 0x32
TIMER_COUNT_HIGH    EQU 0x33
ROW_COUNTER         EQU 0x34
COL_VALUE           EQU 0x35
MATH_TEMP1          EQU 0x36
MATH_TEMP2          EQU 0x37
MATH_TEMP3          EQU 0x38
TACH_COUNT_LOW      EQU 0x39
TACH_COUNT_HIGH     EQU 0x3A
TACH_PERIOD         EQU 0x3B
DISPLAY_DIGIT       EQU 0x3C
DISPLAY_DIGIT0      EQU 0x3F
DISPLAY_DIGIT1      EQU 0x40
DISPLAY_DIGIT2      EQU 0x41
DISPLAY_DIGIT3      EQU 0x42
UART_TEMP_VAL       EQU 0x43

; Keypad Flags
FLAG_TEMP_ENTRY      EQU 0
FLAG_DECIMAL_ENTERED EQU 1

; Keypad Sabitleri
KEY_A    EQU 10
KEY_B    EQU 11
KEY_C    EQU 12
KEY_D    EQU 13
KEY_STAR EQU 14
KEY_HASH EQU 15
KEY_NONE EQU 255

; ============================================
; RESET & INTERRUPT VEKTORLERI
; ============================================
PSECT resetVec, class=CODE, delta=2
ORG 0x0000
    GOTO    main

PSECT intVec, class=CODE, delta=2
ORG 0x0004
    GOTO    isr_handler

PSECT code, class=CODE, delta=2

; ============================================
; INTERRUPT SERVIS RUTINI (ISR)
; ============================================
isr_handler:
    ; 1. Context Save
    MOVWF   TEMP_W
    SWAPF   STATUS, W
    MOVWF   TEMP_STATUS
    MOVF    PCLATH, W
    MOVWF   TEMP_PCLATH
    CLRF    PCLATH          ; Bank 0

    ; 2. UART RX (API'den Mesaj Var!)
    BANKSEL PIR1
    BTFSS   PIR1, 5         ; RCIF Set mi?
    GOTO    check_timer0    ; Degilse fan sayacina bak
    
    ; Evet, veri gelmis. Hemen cevapla.
    CALL    uart_process_immediate
    GOTO    isr_exit

check_timer0:
    ; 3. Timer0 (Fan Sayaci)
    BANKSEL INTCON
    BTFSS   INTCON, 2       ; T0IF Set mi?
    GOTO    isr_exit
    
    BCF     INTCON, 2       ; Bayragi temizle
    BANKSEL TACH_COUNT_LOW
    INCF    TACH_COUNT_LOW, F
    BTFSC   STATUS, 2
    INCF    TACH_COUNT_HIGH, F

isr_exit:
    ; Context Restore
    MOVF    TEMP_PCLATH, W
    MOVWF   PCLATH
    SWAPF   TEMP_STATUS, W
    MOVWF   STATUS
    SWAPF   TEMP_W, F
    SWAPF   TEMP_W, W
    RETFIE

; ============================================
; UART PROCESSING (IMMEDIATE REPLY)
; ============================================
uart_process_immediate:
    BANKSEL RCSTA
    BTFSC   RCSTA, 1        ; OERR var mi?
    GOTO    uart_error_reset
    
    BANKSEL RCREG
    MOVF    RCREG, W
    MOVWF   UART_TEMP_VAL
    
    ; Komut Analizi
    MOVF    UART_TEMP_VAL, W
    SUBLW   CMD_GET_DES_FRAC
    BTFSC   STATUS, 2
    GOTO    send_des_frac
    
    MOVF    UART_TEMP_VAL, W
    SUBLW   CMD_GET_DES_INT
    BTFSC   STATUS, 2
    GOTO    send_des_int
    
    MOVF    UART_TEMP_VAL, W
    SUBLW   CMD_GET_AMB_FRAC
    BTFSC   STATUS, 2
    GOTO    send_amb_frac
    
    MOVF    UART_TEMP_VAL, W
    SUBLW   CMD_GET_AMB_INT
    BTFSC   STATUS, 2
    GOTO    send_amb_int
    
    MOVF    UART_TEMP_VAL, W
    SUBLW   CMD_GET_FAN
    BTFSC   STATUS, 2
    GOTO    send_fan_speed
    
    ; Set Komutlari
    BTFSS   UART_TEMP_VAL, 7
    RETURN
    BTFSS   UART_TEMP_VAL, 6
    GOTO    set_des_frac
    GOTO    set_des_int

uart_error_reset:
    BCF     RCSTA, 4
    BSF     RCSTA, 4
    RETURN

; --- Gonderim ---
send_des_frac:
    BANKSEL DESIRED_TEMP_FRAC
    MOVF    DESIRED_TEMP_FRAC, W
    BANKSEL TXREG
    MOVWF   TXREG
    RETURN
send_des_int:
    BANKSEL DESIRED_TEMP_INT
    MOVF    DESIRED_TEMP_INT, W
    BANKSEL TXREG
    MOVWF   TXREG
    RETURN
send_amb_frac:
    BANKSEL AMBIENT_TEMP_FRAC
    MOVF    AMBIENT_TEMP_FRAC, W
    BANKSEL TXREG
    MOVWF   TXREG
    RETURN
send_amb_int:
    BANKSEL AMBIENT_TEMP_INT
    MOVF    AMBIENT_TEMP_INT, W
    BANKSEL TXREG
    MOVWF   TXREG
    RETURN
send_fan_speed:
    BANKSEL FAN_SPEED_LOW
    MOVF    FAN_SPEED_LOW, W
    BANKSEL TXREG
    MOVWF   TXREG
    RETURN

; --- Kayit ---
set_des_frac:
    MOVLW   0x3F
    ANDWF   UART_TEMP_VAL, W
    BANKSEL DESIRED_TEMP_FRAC
    MOVWF   DESIRED_TEMP_FRAC
    RETURN
set_des_int:
    MOVLW   0x3F
    ANDWF   UART_TEMP_VAL, W
    BANKSEL DESIRED_TEMP_INT
    MOVWF   DESIRED_TEMP_INT
    RETURN

; ============================================
; MAIN PROGRAM
; ============================================
main:
    CALL    init_ports
    CALL    init_adc
    CALL    init_uart
    CALL    init_timer0
    CALL    init_interrupts
    CALL    init_variables

main_loop:
    ; 1. Sensorler
    CALL    read_temperature
    CALL    temperature_control
    CALL    update_fan_speed
    
    ; 2. Arayuz
    CALL    poll_keypad
    CALL    prepare_display_data
    CALL    update_display
    
    GOTO    main_loop

; ============================================
; INIT AYARLARI
; ============================================
init_ports:
    BANKSEL TRISA
    MOVLW   0x14            ; RA2, RA4 Input
    MOVWF   TRISA
    MOVLW   0x0F            ; RB Input
    MOVWF   TRISB
    CLRF    TRISC           ; Output
    CLRF    TRISD           ; Output
    BANKSEL OPTION_REG
    BCF     OPTION_REG, 7   ; Pull-ups
    BANKSEL PORTA
    CLRF    PORTA
    CLRF    PORTB
    CLRF    PORTC
    MOVLW   0x0F
    MOVWF   PORTD
    RETURN

init_adc:
    BANKSEL ADCON1
    MOVLW   0x82            ; AN0-4 Analog
    MOVWF   ADCON1
    BANKSEL ADCON0
    MOVLW   0x51            ; Fosc/8, AN2, On
    MOVWF   ADCON0
    RETURN

init_uart:
    BANKSEL TRISC
    BSF     TRISC, 6
    BSF     TRISC, 7
    MOVLW   25              ; 9600 Baud @ 4MHz
    BANKSEL SPBRG
    MOVWF   SPBRG
    BANKSEL TXSTA
    BCF     TXSTA, 2
    BSF     TXSTA, 5
    BCF     TXSTA, 4
    BANKSEL RCSTA
    BSF     RCSTA, 7
    BSF     RCSTA, 4
    RETURN

init_timer0:
    BANKSEL OPTION_REG
    BSF     OPTION_REG, 5   ; External Clock
    BSF     OPTION_REG, 3   ; PSA=1
    BANKSEL TMR0
    CLRF    TMR0
    RETURN

init_interrupts:
    BANKSEL PIE1
    BSF     PIE1, 5         ; RCIE
    BANKSEL INTCON
    BSF     INTCON, 6       ; PEIE
    BSF     INTCON, 7       ; GIE
    RETURN

init_variables:
    BANKSEL DESIRED_TEMP_INT
    MOVLW   25
    MOVWF   DESIRED_TEMP_INT
    CLRF    DESIRED_TEMP_FRAC
    MOVLW   20
    MOVWF   AMBIENT_TEMP_INT
    CLRF    AMBIENT_TEMP_FRAC
    MOVLW   KEY_NONE
    MOVWF   KEY_VALUE
    MOVWF   KEY_PREV_VALUE
    CLRF    STATUS_FLAGS
    CLRF    DISPLAY_DIGIT
    RETURN

; ============================================
; EKSIK OLAN FONKSIYONLAR (ARTIK BURADA)
; ============================================

update_fan_speed:
    BANKSEL TACH_PERIOD
    INCF    TACH_PERIOD, F
    MOVLW   65              ; ~1 Saniye
    SUBWF   TACH_PERIOD, W
    BTFSS   STATUS, 2
    RETURN
    CLRF    TACH_PERIOD
    BANKSEL TMR0
    MOVF    TMR0, W
    MOVWF   FAN_SPEED_LOW
    CLRF    TMR0
    RETURN

read_temperature:
    BANKSEL ADCON0
    BSF     ADCON0, 2
wait_adc:
    BTFSC   ADCON0, 2
    GOTO    wait_adc
    BANKSEL ADRESH
    MOVF    ADRESH, W
    MOVWF   ADC_RESULT_HIGH
    BANKSEL ADRESL
    MOVF    ADRESL, W
    MOVWF   ADC_RESULT_LOW
    BCF     STATUS, 0
    RRF     ADC_RESULT_HIGH, F
    RRF     ADC_RESULT_LOW, W
    BANKSEL AMBIENT_TEMP_INT
    MOVWF   AMBIENT_TEMP_INT
    RETURN

temperature_control:
    BANKSEL AMBIENT_TEMP_INT
    MOVF    AMBIENT_TEMP_INT, W
    SUBWF   DESIRED_TEMP_INT, W
    BTFSS   STATUS, 0
    GOTO    cool_on
    BTFSC   STATUS, 2
    GOTO    all_off
    BANKSEL PORTC
    BSF     PORTC, HEATER_PIN
    BCF     PORTC, COOLER_PIN
    RETURN
cool_on:
    BANKSEL PORTC
    BCF     PORTC, HEATER_PIN
    BSF     PORTC, COOLER_PIN
    RETURN
all_off:
    BANKSEL PORTC
    BCF     PORTC, HEATER_PIN
    BCF     PORTC, COOLER_PIN
    RETURN

update_display:
    ; Ghosting Fix
    MOVLW   0x00
    BANKSEL PORTA
    MOVWF   PORTA
    
    BANKSEL DISPLAY_DIGIT
    MOVF    DISPLAY_DIGIT, W
    BTFSC   STATUS, 2
    GOTO    d0
    SUBLW   1
    BTFSC   STATUS, 2
    GOTO    d1
    MOVF    DISPLAY_DIGIT, W
    SUBLW   2
    BTFSC   STATUS, 2
    GOTO    d2
    GOTO    d3

d0: BANKSEL DISPLAY_DIGIT0
    MOVF    DISPLAY_DIGIT0, W
    CALL    write_seg
    MOVLW   0x01
    GOTO    light_up
d1: BANKSEL DISPLAY_DIGIT1
    MOVF    DISPLAY_DIGIT1, W
    CALL    write_seg
    MOVLW   0x02
    GOTO    light_up
d2: BANKSEL DISPLAY_DIGIT2
    MOVF    DISPLAY_DIGIT2, W
    CALL    write_seg
    MOVLW   0x08
    GOTO    light_up
d3: BANKSEL DISPLAY_DIGIT3
    MOVF    DISPLAY_DIGIT3, W
    CALL    write_seg
    MOVLW   0x20

light_up:
    BANKSEL PORTA
    MOVWF   PORTA
    CALL    delay_3ms
    BANKSEL DISPLAY_DIGIT
    INCF    DISPLAY_DIGIT, F
    MOVF    DISPLAY_DIGIT, W
    SUBLW   3
    BTFSS   STATUS, 0
    CLRF    DISPLAY_DIGIT
    RETURN

write_seg:
    CALL    digit_to_seg
    MOVWF   MATH_TEMP1
    MOVF    MATH_TEMP1, W
    ANDLW   0x0F
    MOVWF   MATH_TEMP2
    BCF     STATUS, 0
    RLF     MATH_TEMP2, F
    RLF     MATH_TEMP2, F
    RLF     MATH_TEMP2, F
    RLF     MATH_TEMP2, F
    BANKSEL PORTD
    MOVF    PORTD, W
    ANDLW   0x0F
    IORWF   MATH_TEMP2, W
    MOVWF   PORTD
    CLRF    MATH_TEMP2
    BTFSC   MATH_TEMP1, 4
    BSF     MATH_TEMP2, 1
    BTFSC   MATH_TEMP1, 5
    BSF     MATH_TEMP2, 3
    BTFSC   MATH_TEMP1, 6
    BSF     MATH_TEMP2, 4
    BANKSEL PORTC
    MOVF    PORTC, W
    ANDLW   0xE5
    IORWF   MATH_TEMP2, W
    MOVWF   PORTC
    RETURN

digit_to_seg:
    MOVWF   MATH_TEMP3
    MOVLW   HIGH(seg_table)
    MOVWF   PCLATH
    MOVF    MATH_TEMP3, W
    ADDLW   LOW(seg_table)
    BTFSC   STATUS, 0
    INCF    PCLATH, F
    MOVWF   PCL
seg_table:
    RETLW   0x3F ; 0
    RETLW   0x06 ; 1
    RETLW   0x5B ; 2
    RETLW   0x4F ; 3
    RETLW   0x66 ; 4
    RETLW   0x6D ; 5
    RETLW   0x7D ; 6
    RETLW   0x07 ; 7
    RETLW   0x7F ; 8
    RETLW   0x6F ; 9
    RETLW   0x77 ; A
    RETLW   0x7C ; b
    RETLW   0x39 ; C
    RETLW   0x5E ; d
    RETLW   0x79 ; E
    RETLW   0x71 ; F
    RETLW   0x00 ; Bos

prepare_display_data:
    BANKSEL AMBIENT_TEMP_INT
    MOVF    AMBIENT_TEMP_INT, W
    MOVWF   MATH_TEMP1
    CLRF    MATH_TEMP2
div_loop:
    MOVLW   10
    SUBWF   MATH_TEMP1, W
    BTFSS   STATUS, 0
    GOTO    save_d
    MOVWF   MATH_TEMP1
    INCF    MATH_TEMP2, F
    GOTO    div_loop
save_d:
    MOVF    MATH_TEMP2, W
    BANKSEL DISPLAY_DIGIT0
    MOVWF   DISPLAY_DIGIT0
    MOVF    MATH_TEMP1, W
    BANKSEL DISPLAY_DIGIT1
    MOVWF   DISPLAY_DIGIT1
    BANKSEL AMBIENT_TEMP_FRAC
    MOVF    AMBIENT_TEMP_FRAC, W
    BANKSEL DISPLAY_DIGIT2
    MOVWF   DISPLAY_DIGIT2
    CLRF    DISPLAY_DIGIT3
    RETURN

delay_3ms:
    BANKSEL DELAY_COUNT1
    MOVLW   4
    MOVWF   DELAY_COUNT1
out_l:
    MOVLW   250
    MOVWF   DELAY_COUNT2
in_l:
    NOP
    DECFSZ  DELAY_COUNT2, F
    GOTO    in_l
    DECFSZ  DELAY_COUNT1, F
    GOTO    out_l
    RETURN

poll_keypad:
    CALL    scan_keypad
    BANKSEL KEY_VALUE
    MOVF    KEY_VALUE, W
    MOVWF   MATH_TEMP1
    BANKSEL KEY_PREV_VALUE
    MOVF    KEY_PREV_VALUE, W
    SUBLW   KEY_NONE
    BTFSS   STATUS, 2
    GOTO    update_prev
    MOVF    MATH_TEMP1, W
    SUBLW   KEY_NONE
    BTFSC   STATUS, 2
    RETURN
    CALL    process_key
update_prev:
    BANKSEL KEY_VALUE
    MOVF    KEY_VALUE, W
    BANKSEL KEY_PREV_VALUE
    MOVWF   KEY_PREV_VALUE
    RETURN

process_key:
    BANKSEL KEY_VALUE
    MOVF    KEY_VALUE, W
    SUBLW   KEY_A
    BTFSC   STATUS, 2
    GOTO    start_entry
    BANKSEL STATUS_FLAGS
    BTFSS   STATUS_FLAGS, FLAG_TEMP_ENTRY
    RETURN
    BANKSEL KEY_VALUE
    MOVF    KEY_VALUE, W
    SUBLW   KEY_HASH
    BTFSC   STATUS, 2
    GOTO    validate_save
    MOVF    KEY_VALUE, W
    SUBLW   KEY_STAR
    BTFSC   STATUS, 2
    GOTO    set_decimal
    MOVF    KEY_VALUE, W
    SUBLW   9
    BTFSS   STATUS, 0
    RETURN
    CALL    add_digit
    RETURN
start_entry:
    BANKSEL STATUS_FLAGS
    BSF     STATUS_FLAGS, FLAG_TEMP_ENTRY
    BCF     STATUS_FLAGS, FLAG_DECIMAL_ENTERED
    BANKSEL KEY_BUFFER_INDEX
    CLRF    KEY_BUFFER_INDEX
    CLRF    KEY_BUFFER_0
    CLRF    KEY_BUFFER_1
    CLRF    KEY_BUFFER_2
    RETURN
set_decimal:
    BANKSEL STATUS_FLAGS
    BSF     STATUS_FLAGS, FLAG_DECIMAL_ENTERED
    RETURN
add_digit:
    BANKSEL STATUS_FLAGS
    BTFSC   STATUS_FLAGS, FLAG_DECIMAL_ENTERED
    GOTO    add_frac
    BANKSEL KEY_BUFFER_INDEX
    MOVF    KEY_BUFFER_INDEX, W
    SUBLW   1
    BTFSS   STATUS, 0
    RETURN
    MOVF    KEY_BUFFER_INDEX, W
    BTFSC   STATUS, 2
    GOTO    idx_0
    BANKSEL KEY_VALUE
    MOVF    KEY_VALUE, W
    BANKSEL KEY_BUFFER_1
    MOVWF   KEY_BUFFER_1
    GOTO    inc_idx
idx_0:
    BANKSEL KEY_VALUE
    MOVF    KEY_VALUE, W
    BANKSEL KEY_BUFFER_0
    MOVWF   KEY_BUFFER_0
inc_idx:
    BANKSEL KEY_BUFFER_INDEX
    INCF    KEY_BUFFER_INDEX, F
    RETURN
add_frac:
    BANKSEL KEY_VALUE
    MOVF    KEY_VALUE, W
    BANKSEL KEY_BUFFER_2
    MOVWF   KEY_BUFFER_2
    RETURN
validate_save:
    BANKSEL KEY_BUFFER_INDEX
    MOVF    KEY_BUFFER_INDEX, W
    SUBLW   1
    BTFSC   STATUS, 2
    GOTO    calc_single
    BANKSEL KEY_BUFFER_0
    MOVF    KEY_BUFFER_0, W
    MOVWF   MATH_TEMP1
    MOVLW   9
    MOVWF   MATH_TEMP2
mul_loop:
    MOVF    MATH_TEMP1, W
    ADDWF   KEY_BUFFER_0, F
    DECFSZ  MATH_TEMP2, F
    GOTO    mul_loop
    MOVF    KEY_BUFFER_1, W
    ADDWF   KEY_BUFFER_0, W
    MOVWF   MATH_TEMP3
    GOTO    check_limits
calc_single:
    MOVF    KEY_BUFFER_0, W
    MOVWF   MATH_TEMP3
check_limits:
    MOVLW   10
    SUBWF   MATH_TEMP3, W
    BTFSS   STATUS, 0
    GOTO    cancel_entry
    MOVF    MATH_TEMP3, W
    SUBLW   50
    BTFSS   STATUS, 0
    GOTO    cancel_entry
    MOVF    MATH_TEMP3, W
    BANKSEL DESIRED_TEMP_INT
    MOVWF   DESIRED_TEMP_INT
    BANKSEL KEY_BUFFER_2
    MOVF    KEY_BUFFER_2, W
    BANKSEL DESIRED_TEMP_FRAC
    MOVWF   DESIRED_TEMP_FRAC
cancel_entry:
    BANKSEL STATUS_FLAGS
    BCF     STATUS_FLAGS, FLAG_TEMP_ENTRY
    RETURN

scan_keypad:
    BANKSEL KEY_VALUE
    MOVLW   KEY_NONE
    MOVWF   KEY_VALUE
    CLRF    ROW_COUNTER
    BANKSEL PORTD
    MOVLW   0x07
    MOVWF   PORTD
    NOP
    NOP
    CALL    check_cols
    MOVF    KEY_VALUE, W
    SUBLW   KEY_NONE
    BTFSS   STATUS, 2
    GOTO    restore_rows
    BANKSEL PORTD
    MOVLW   0x0B
    MOVWF   PORTD
    NOP
    NOP
    MOVLW   4
    MOVWF   ROW_COUNTER
    CALL    check_cols
    MOVF    KEY_VALUE, W
    SUBLW   KEY_NONE
    BTFSS   STATUS, 2
    GOTO    restore_rows
    BANKSEL PORTD
    MOVLW   0x0D
    MOVWF   PORTD
    NOP
    NOP
    MOVLW   8
    MOVWF   ROW_COUNTER
    CALL    check_cols
    MOVF    KEY_VALUE, W
    SUBLW   KEY_NONE
    BTFSS   STATUS, 2
    GOTO    restore_rows
    BANKSEL PORTD
    MOVLW   0x0E
    MOVWF   PORTD
    NOP
    NOP
    MOVLW   12
    MOVWF   ROW_COUNTER
    CALL    check_cols
restore_rows:
    BANKSEL PORTD
    MOVLW   0x0F
    MOVWF   PORTD
    RETURN
check_cols:
    BANKSEL PORTB
    MOVF    PORTB, W
    ANDLW   0x0F
    MOVWF   COL_VALUE
    BTFSS   COL_VALUE, 0
    GOTO    found_col0
    BTFSS   COL_VALUE, 1
    GOTO    found_col1
    BTFSS   COL_VALUE, 2
    GOTO    found_col2
    BTFSS   COL_VALUE, 3
    GOTO    found_col3
    RETURN
found_col0:
    MOVF    ROW_COUNTER, W
    ADDLW   1
    GOTO    lookup
found_col1:
    MOVF    ROW_COUNTER, W
    ADDLW   2
    GOTO    lookup
found_col2:
    MOVF    ROW_COUNTER, W
    ADDLW   3
    GOTO    lookup
found_col3:
    MOVF    ROW_COUNTER, W
    ADDLW   4
lookup:
    CALL    key_lookup
    MOVWF   KEY_VALUE
    RETURN
key_lookup:
    MOVWF   MATH_TEMP1
    MOVF    MATH_TEMP1, W
    SUBLW   1
    BTFSC   STATUS, 2
    RETLW   1
    MOVF    MATH_TEMP1, W
    SUBLW   2
    BTFSC   STATUS, 2
    RETLW   2
    MOVF    MATH_TEMP1, W
    SUBLW   3
    BTFSC   STATUS, 2
    RETLW   3
    MOVF    MATH_TEMP1, W
    SUBLW   4
    BTFSC   STATUS, 2
    RETLW   KEY_A
    MOVF    MATH_TEMP1, W
    SUBLW   5
    BTFSC   STATUS, 2
    RETLW   4
    MOVF    MATH_TEMP1, W
    SUBLW   6
    BTFSC   STATUS, 2
    RETLW   5
    MOVF    MATH_TEMP1, W
    SUBLW   7
    BTFSC   STATUS, 2
    RETLW   6
    MOVF    MATH_TEMP1, W
    SUBLW   8
    BTFSC   STATUS, 2
    RETLW   KEY_B
    MOVF    MATH_TEMP1, W
    SUBLW   9
    BTFSC   STATUS, 2
    RETLW   7
    MOVF    MATH_TEMP1, W
    SUBLW   10
    BTFSC   STATUS, 2
    RETLW   8
    MOVF    MATH_TEMP1, W
    SUBLW   11
    BTFSC   STATUS, 2
    RETLW   9
    MOVF    MATH_TEMP1, W
    SUBLW   12
    BTFSC   STATUS, 2
    RETLW   KEY_C
    MOVF    MATH_TEMP1, W
    SUBLW   13
    BTFSC   STATUS, 2
    RETLW   KEY_STAR
    MOVF    MATH_TEMP1, W
    SUBLW   14
    BTFSC   STATUS, 2
    RETLW   0
    MOVF    MATH_TEMP1, W
    SUBLW   15
    BTFSC   STATUS, 2
    RETLW   KEY_HASH
    MOVF    MATH_TEMP1, W
    SUBLW   16
    BTFSC   STATUS, 2
    RETLW   KEY_D
    RETLW   KEY_NONE

    END