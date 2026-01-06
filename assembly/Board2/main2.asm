#include <xc.inc>

; ============================================
; Dosya: main.asm Final Fix v3
; Ozet: 
; 1. LDR/Pot kullaniminda UART'tan kalan
;    kesirli kismin (Fraction) temizlenmesi saglandi.
; ============================================

CONFIG FOSC = HS
CONFIG WDTE = OFF
CONFIG PWRTE = ON
CONFIG BOREN = OFF
CONFIG LVP = OFF
CONFIG CPD = OFF
CONFIG WRT = OFF
CONFIG CP = OFF

; ----- DEGISKENLER -----
VAR_START       EQU 0x20
TARGET_POS      EQU 0x20
CURRENT_POS     EQU 0x21
STEP_STATE      EQU 0x22
LDR_VALUE       EQU 0x23
DISP_TEMP       EQU 0x24
DISP_PRESS_H    EQU 0x25
DISP_PRESS_L    EQU 0x26
DELAY_VAR1      EQU 0x27
DELAY_VAR2      EQU 0x28
LCD_TEMP        EQU 0x29
MATH_TEMP       EQU 0x2A
LCD_UPDATE_CNT  EQU 0x2B
TEMP_CALC       EQU 0x2C
NUM_REM         EQU 0x2D
UART_VAL        EQU 0x2E
I2C_BYTE        EQU 0x2F
I2C_COUNT       EQU 0x30
BMP_TIMER       EQU 0x31
LAST_ADC_VAL    EQU 0x32
TARGET_POS_FRAC EQU 0x33
MOTOR_LOOP_CNT  EQU 0x34
SYSTEM_FLAGS    EQU 0x35

; ----- PINLER -----
LCD_RW          EQU 0       ; RD0
LCD_RS          EQU 2       ; RD2
LCD_EN          EQU 3       ; RD3

; I2C
SCL_PIN         EQU 3       ; RC3
SDA_PIN         EQU 4       ; RC4

PSECT resetVec, class=CODE, delta=2
ORG 0x0000
    GOTO    main

PSECT code, class=CODE, delta=2
main:
    ; 1. PORT AYARLARI
    BANKSEL TRISB
    CLRF    TRISB
    BANKSEL TRISD
    CLRF    TRISD
    BANKSEL TRISA
    MOVLW   0xFF
    MOVWF   TRISA
    
    BANKSEL TRISC
    BCF     TRISC, SCL_PIN
    BCF     TRISC, SDA_PIN
    BSF     TRISC, 7
    BCF     TRISC, 6
    
    BANKSEL PORTC
    BSF     PORTC, SCL_PIN
    BSF     PORTC, SDA_PIN
    
    BANKSEL PORTB
    CLRF    PORTB
    BANKSEL PORTD
    CLRF    PORTD
    BCF     PORTD, LCD_RW
    
    ; Motor Baslangic
    MOVLW   0x01
    MOVWF   PORTB
    
    ; Degiskenleri Sifirla
    CLRF    CURRENT_POS
    CLRF    STEP_STATE
    CLRF    LCD_UPDATE_CNT
    CLRF    LAST_ADC_VAL
    CLRF    TARGET_POS_FRAC
    CLRF    MOTOR_LOOP_CNT
    CLRF    SYSTEM_FLAGS
    
    ; Varsayilanlar
    MOVLW   24
    MOVWF   DISP_TEMP
    MOVLW   10
    MOVWF   DISP_PRESS_H
    MOVLW   13
    MOVWF   DISP_PRESS_L

    ; 2. ADC/UART BASLAT
    BANKSEL ADCON1
    MOVLW   0x04
    MOVWF   ADCON1
    BANKSEL ADCON0
    MOVLW   0x81
    MOVWF   ADCON0
    
    CALL    uart_init_polling
    CALL    lcd_init_sequence
    CALL    update_lcd_screen

; ============================================
; ANA DONGU
; ============================================
loop:
    ; A. LDR OKU
    MOVLW   0
    CALL    read_adc_channel
    MOVWF   LDR_VALUE
    
    ; B. BMP180 TASK
    CALL    bmp180_task
    
    ; C. UART KONTROL
    CALL    uart_check_rx
    
    ; D. PERDE KONTROL MANTIGI
    MOVLW   50
    SUBWF   LDR_VALUE, W
    BTFSS   STATUS, 0
    GOTO    mode_night
    
    ; --- Gunduz Modu ---
    BTFSC   SYSTEM_FLAGS, 0
    GOTO    force_recalc_entry
    
    ; 2. POTANS DEGISIM KONTROLU
    MOVLW   1
    CALL    read_adc_channel
    MOVWF   TEMP_CALC
    
    MOVF    TEMP_CALC, W
    ANDLW   0xFC
    MOVWF   DELAY_VAR1
    
    MOVF    LAST_ADC_VAL, W
    ANDLW   0xFC
    SUBWF   DELAY_VAR1, W
    BTFSC   STATUS, 2
    GOTO    motor_logic

    ; --- Degisim Var veya Gece Modundan Ciktik ---
force_recalc_entry:
    BCF     SYSTEM_FLAGS, 0
    
    MOVLW   1
    CALL    read_adc_channel
    MOVWF   TEMP_CALC
    
    MOVF    TEMP_CALC, W
    MOVWF   LAST_ADC_VAL
    
    ; Linear Hesap
    BCF     STATUS, 0
    RRF     TEMP_CALC, W
    MOVWF   MATH_TEMP       ; /2
    
    BCF     STATUS, 0
    RRF     MATH_TEMP, W
    MOVWF   DELAY_VAR1
    BCF     STATUS, 0
    RRF     DELAY_VAR1, W
    MOVWF   DELAY_VAR1      ; /8
    
    BCF     STATUS, 0
    RRF     DELAY_VAR1, W
    MOVWF   DELAY_VAR2
    BCF     STATUS, 0
    RRF     DELAY_VAR2, F
    BCF     STATUS, 0
    RRF     DELAY_VAR2, W
    MOVWF   DELAY_VAR2      ; /64
    
    MOVF    DELAY_VAR1, W
    SUBWF   MATH_TEMP, F
    
    MOVF    DELAY_VAR2, W
    ADDWF   MATH_TEMP, F
    
    MOVLW   100
    SUBWF   MATH_TEMP, W
    BTFSC   STATUS, 0
    GOTO    set_max_100
    
    MOVF    MATH_TEMP, W
    MOVWF   TARGET_POS
    CLRF    TARGET_POS_FRAC ; [DUZELTME] Pot devredeyse kesir 0 olmali
    GOTO    motor_logic

set_max_100:
    MOVLW   100
    MOVWF   TARGET_POS
    CLRF    TARGET_POS_FRAC ; [DUZELTME] Max sinirda kesir 0 olmali
    GOTO    motor_logic

mode_night:
    BSF     SYSTEM_FLAGS, 0
    MOVLW   100
    MOVWF   TARGET_POS
    CLRF    TARGET_POS_FRAC ; [DUZELTME] Gece modunda kesir 0 olmali
    
motor_logic:
    ; Hedef vs Mevcut Konum
    MOVF    TARGET_POS, W
    SUBWF   CURRENT_POS, W
    BTFSC   STATUS, 2
    GOTO    check_lcd
    
    BANKSEL CURRENT_POS
    MOVF    CURRENT_POS, W
    SUBWF   TARGET_POS, W
    BTFSS   STATUS, 0
    GOTO    go_back
    GOTO    go_fwd

; ============================================
; STEP MOTOR HAREKET
; ============================================

go_fwd:
    MOVLW   10
    MOVWF   MOTOR_LOOP_CNT
fwd_loop:
    INCF    STEP_STATE, F
    MOVLW   4
    SUBWF   STEP_STATE, W
    BTFSC   STATUS, 0
    CLRF    STEP_STATE
    CALL    set_pins_manual
    CALL    delay_motor     
    DECFSZ  MOTOR_LOOP_CNT, F
    GOTO    fwd_loop
    INCF    CURRENT_POS, F
    GOTO    check_lcd

go_back:
    MOVLW   10
    MOVWF   MOTOR_LOOP_CNT
back_loop:
    MOVF    STEP_STATE, W
    BTFSC   STATUS, 2
    GOTO    set_max_st
    DECF    STEP_STATE, F
    GOTO    apply_back
set_max_st:
    MOVLW   3
    MOVWF   STEP_STATE
apply_back:
    CALL    set_pins_manual
    CALL    delay_motor
    DECFSZ  MOTOR_LOOP_CNT, F
    GOTO    back_loop
    DECF    CURRENT_POS, F
    GOTO    check_lcd

check_lcd:
    INCF    LCD_UPDATE_CNT, F
    MOVLW   20
    SUBWF   LCD_UPDATE_CNT, W
    BTFSS   STATUS, 0
    GOTO    loop
    CLRF    LCD_UPDATE_CNT
    CALL    update_lcd_values
    GOTO    loop

; ============================================
; BMP180 TASK
; ============================================
bmp180_task:
    INCF    BMP_TIMER, F
    MOVF    BMP_TIMER, W
    SUBLW   10
    BTFSS   STATUS, 2
    GOTO    check_read
    CALL    i2c_start
    MOVLW   0xEE
    CALL    i2c_write
    MOVLW   0xF4
    CALL    i2c_write
    MOVLW   0x2E
    CALL    i2c_write
    CALL    i2c_stop
    RETURN
check_read:
    MOVF    BMP_TIMER, W
    SUBLW   30
    BTFSS   STATUS, 2
    GOTO    check_reset
    CALL    i2c_start
    MOVLW   0xEE
    CALL    i2c_write
    MOVLW   0xF6
    CALL    i2c_write
    CALL    i2c_stop
    CALL    i2c_start
    MOVLW   0xEF
    CALL    i2c_write
    CALL    i2c_read
    MOVWF   DISP_TEMP
    CALL    i2c_stop
    RETURN
check_reset:
    MOVF    BMP_TIMER, W
    SUBLW   200
    BTFSC   STATUS, 0
    CLRF    BMP_TIMER
    RETURN

; ============================================
; SOFTWARE I2C
; ============================================
sda_low:
    BANKSEL PORTC
    BCF     PORTC, SDA_PIN
    BANKSEL TRISC
    BCF     TRISC, SDA_PIN
    RETURN
sda_high:
    BANKSEL PORTC
    BSF     PORTC, SDA_PIN
    BANKSEL TRISC
    BCF     TRISC, SDA_PIN
    RETURN
scl_low:
    BANKSEL PORTC
    BCF     PORTC, SCL_PIN
    BANKSEL TRISC
    BCF     TRISC, SCL_PIN
    RETURN
scl_high:
    BANKSEL PORTC
    BSF     PORTC, SCL_PIN
    BANKSEL TRISC
    BCF     TRISC, SCL_PIN
    RETURN
sda_input:
    BANKSEL TRISC
    BSF     TRISC, SDA_PIN
    RETURN
i2c_start:
    CALL    sda_high
    CALL    scl_high
    NOP
    CALL    sda_low
    NOP
    CALL    scl_low
    RETURN
i2c_stop:
    CALL    sda_low
    CALL    scl_high
    NOP
    CALL    sda_high
    RETURN
i2c_write:
    MOVWF   I2C_BYTE
    MOVLW   8
    MOVWF   I2C_COUNT
w_loop:
    RLF     I2C_BYTE, F
    BTFSC   STATUS, 0
    GOTO    w_1
    CALL    sda_low
    GOTO    w_clk
w_1:
    CALL    sda_high
w_clk:
    NOP
    CALL    scl_high
    NOP
    CALL    scl_low
    DECFSZ  I2C_COUNT, F
    GOTO    w_loop
    CALL    sda_input
    CALL    scl_high
    NOP
    CALL    scl_low
    CALL    sda_high
    RETURN
i2c_read:
    MOVLW   8
    MOVWF   I2C_COUNT
    CLRF    I2C_BYTE
    CALL    sda_input
r_loop:
    CALL    scl_high
    NOP
    BANKSEL PORTC
    BTFSS   PORTC, SDA_PIN
    BCF     STATUS, 0
    BTFSC   PORTC, SDA_PIN
    BSF     STATUS, 0
    RLF     I2C_BYTE, F
    CALL    scl_low
    DECFSZ  I2C_COUNT, F
    GOTO    r_loop
    CALL    sda_high
    CALL    scl_high
    NOP
    CALL    scl_low
    MOVF    I2C_BYTE, W
    RETURN

; ============================================
; UART (POLLING)
; ============================================
uart_init_polling:
    BANKSEL SPBRG
    MOVLW   25
    MOVWF   SPBRG
    BANKSEL TXSTA
    BSF     TXSTA, 2
    BCF     TXSTA, 4
    BSF     TXSTA, 5
    BANKSEL RCSTA
    BSF     RCSTA, 7
    BSF     RCSTA, 4
    BANKSEL PORTA
    RETURN

uart_check_rx:
    BANKSEL PIR1
    BTFSS   PIR1, 5
    RETURN
    BANKSEL RCREG
    MOVF    RCREG, W
    MOVWF   UART_VAL
    BANKSEL PORTA
    ; KOMUTLAR
    MOVF    UART_VAL, W
    SUBLW   0x01
    BTFSC   STATUS, 2
    GOTO    u_send_curt_frac
    MOVF    UART_VAL, W
    SUBLW   0x02
    BTFSC   STATUS, 2
    GOTO    u_send_curt
    MOVF    UART_VAL, W
    SUBLW   0x03
    BTFSC   STATUS, 2
    GOTO    u_send_zero
    MOVF    UART_VAL, W
    SUBLW   0x04
    BTFSC   STATUS, 2
    GOTO    u_send_temp
    MOVF    UART_VAL, W
    SUBLW   0x05
    BTFSC   STATUS, 2
    GOTO    u_send_zero
    MOVF    UART_VAL, W
    SUBLW   0x06
    BTFSC   STATUS, 2
    GOTO    u_send_press
    MOVF    UART_VAL, W
    SUBLW   0x07
    BTFSC   STATUS, 2
    GOTO    u_send_zero
    MOVF    UART_VAL, W
    SUBLW   0x08
    BTFSC   STATUS, 2
    GOTO    u_send_light
    ; SET Komutlari
    MOVF    UART_VAL, W
    ANDLW   0xC0
    SUBLW   0x80
    BTFSC   STATUS, 2
    GOTO    u_set_curt_frac
    MOVF    UART_VAL, W
    ANDLW   0xC0
    SUBLW   0xC0
    BTFSC   STATUS, 2
    GOTO    u_set_curt
    RETURN

u_send_zero:
    MOVLW   0
    GOTO    u_tx
u_send_curt_frac:
    MOVF    TARGET_POS_FRAC, W
    GOTO    u_tx
u_send_curt:
    MOVF    TARGET_POS, W
    GOTO    u_tx
u_send_temp:
    MOVF    DISP_TEMP, W
    GOTO    u_tx
u_send_press:
    MOVF    DISP_PRESS_L, W 
    GOTO    u_tx
u_send_light:
    MOVF    LDR_VALUE, W
    GOTO    u_tx
u_set_curt_frac:
    MOVLW   0x3F
    ANDWF   UART_VAL, W     
    MOVWF   TARGET_POS_FRAC 
    RETURN
u_set_curt:
    MOVLW   0x3F
    ANDWF   UART_VAL, W 
    MOVWF   TARGET_POS
    RETURN
u_tx:
    BANKSEL TXREG
    MOVWF   TXREG
    BANKSEL TXSTA
w_tx:
    BTFSS   TXSTA, 1
    GOTO    w_tx
    BANKSEL PORTA
    RETURN

; ============================================
; PIN VE DELAY
; ============================================
set_pins_manual:
    MOVF    STEP_STATE, W
    SUBLW   0
    BTFSC   STATUS, 2
    GOTO    p1
    MOVF    STEP_STATE, W
    SUBLW   1
    BTFSC   STATUS, 2
    GOTO    p2
    MOVF    STEP_STATE, W
    SUBLW   2
    BTFSC   STATUS, 2
    GOTO    p3
    GOTO    p4
p1: MOVLW 0x01
    MOVWF PORTB
    RETURN
p2: MOVLW 0x02
    MOVWF PORTB
    RETURN
p3: MOVLW 0x04
    MOVWF PORTB
    RETURN
p4: MOVLW 0x08
    MOVWF PORTB
    RETURN

read_adc_channel:
    BANKSEL ADCON0
    MOVWF   MATH_TEMP
    BCF     ADCON0, 3
    BCF     ADCON0, 4
    BCF     ADCON0, 5
    BTFSC   MATH_TEMP, 0
    BSF     ADCON0, 3
    BSF     ADCON0, 0
    CALL    delay_short
    BSF     ADCON0, 2
w_ad:
    BTFSC   ADCON0, 2
    GOTO    w_ad
    BANKSEL ADRESH
    MOVF    ADRESH, W
    BANKSEL VAR_START
    RETURN

lcd_init_sequence:
    CALL    delay_long
    BANKSEL PORTD
    BCF     PORTD, LCD_RS
    BCF     PORTD, LCD_EN
    MOVLW   0x03
    CALL    lnib
    CALL    delay_long
    MOVLW   0x03
    CALL    lnib
    CALL    delay_short
    MOVLW   0x03
    CALL    lnib
    CALL    delay_short
    MOVLW   0x02
    CALL    lnib
    CALL    delay_short
    MOVLW   0x28
    CALL    lcd_cmd
    MOVLW   0x0C
    CALL    lcd_cmd
    MOVLW   0x06
    CALL    lcd_cmd
    MOVLW   0x01
    CALL    lcd_cmd
    CALL    delay_long
    RETURN

lnib:
    MOVWF   MATH_TEMP
    SWAPF   MATH_TEMP, W
    ANDLW   0xF0
    MOVWF   LCD_TEMP
    MOVF    PORTD, W
    ANDLW   0x0F
    IORWF   LCD_TEMP, W
    MOVWF   PORTD
    BSF     PORTD, LCD_EN
    NOP
    BCF     PORTD, LCD_EN
    RETURN

lcd_byte:
    MOVWF   MATH_TEMP
    MOVF    MATH_TEMP, W
    ANDLW   0xF0
    MOVWF   LCD_TEMP
    MOVF    PORTD, W
    ANDLW   0x0F
    IORWF   LCD_TEMP, W
    MOVWF   PORTD
    BSF     PORTD, LCD_EN
    NOP
    BCF     PORTD, LCD_EN
    SWAPF   MATH_TEMP, W
    ANDLW   0xF0
    MOVWF   LCD_TEMP
    MOVF    PORTD, W
    ANDLW   0x0F
    IORWF   LCD_TEMP, W
    MOVWF   PORTD
    BSF     PORTD, LCD_EN
    NOP
    BCF     PORTD, LCD_EN
    CALL    delay_short
    RETURN

lcd_cmd:
    BANKSEL PORTD
    BCF     PORTD, LCD_RS
    CALL    lcd_byte
    RETURN
lcd_set_cursor:
    BANKSEL PORTD
    BCF     PORTD, LCD_RS
    CALL    lcd_byte
    RETURN
lcd_data:
    BANKSEL PORTD
    BSF     PORTD, LCD_RS
    CALL    lcd_byte
    RETURN

update_lcd_screen:
    MOVLW   0x80
    CALL    lcd_set_cursor
    MOVLW   'D'
    CALL    lcd_data
    MOVLW   ':'
    CALL    lcd_data
    MOVLW   0x89
    CALL    lcd_set_cursor
    MOVLW   'P'
    CALL    lcd_data
    MOVLW   ':'
    CALL    lcd_data
    RETURN

update_lcd_values:
    MOVLW   0x80
    CALL    lcd_set_cursor
    MOVLW   'D'
    CALL    lcd_data
    MOVLW   ':'
    CALL    lcd_data
    MOVF    DISP_TEMP, W
    CALL    print_num
    MOVLW   'C'
    CALL    lcd_data
    MOVLW   ' '
    CALL    lcd_data
    MOVLW   'P'
    CALL    lcd_data
    MOVLW   ':'
    CALL    lcd_data
    MOVF    DISP_PRESS_H, W
    CALL    print_2dig
    MOVF    DISP_PRESS_L, W
    CALL    print_2dig
    
    MOVLW   0xC0
    CALL    lcd_set_cursor
    MOVLW   'L'
    CALL    lcd_data
    MOVLW   ':'
    CALL    lcd_data
    MOVF    LDR_VALUE, W
    CALL    print_num
    MOVLW   ' '
    CALL    lcd_data
    MOVLW   'C'
    CALL    lcd_data
    MOVLW   ':'
    CALL    lcd_data
    MOVF    CURRENT_POS, W
    CALL    print_num
    MOVLW   '.'
    CALL    lcd_data
    MOVF    TARGET_POS_FRAC, W
    CALL    print_2dig
    MOVLW   '%'
    CALL    lcd_data
    RETURN

print_num:
    MOVWF   NUM_REM
    MOVLW   '0'
    MOVWF   DELAY_VAR1
c100:
    MOVLW   100
    SUBWF   NUM_REM, W
    BTFSS   STATUS, 0
    GOTO    p100
    MOVWF   NUM_REM
    INCF    DELAY_VAR1, F
    GOTO    c100
p100:
    MOVF    DELAY_VAR1, W
    CALL    lcd_data
    MOVLW   '0'
    MOVWF   DELAY_VAR1
c10:
    MOVLW   10
    SUBWF   NUM_REM, W
    BTFSS   STATUS, 0
    GOTO    p10
    MOVWF   NUM_REM
    INCF    DELAY_VAR1, F
    GOTO    c10
p10:
    MOVF    DELAY_VAR1, W
    CALL    lcd_data
    MOVF    NUM_REM, W
    ADDLW   '0'
    CALL    lcd_data
    RETURN

print_2dig:
    MOVWF   NUM_REM
    MOVLW   '0'
    MOVWF   DELAY_VAR1
c20:
    MOVLW   10
    SUBWF   NUM_REM, W
    BTFSS   STATUS, 0
    GOTO    p20
    MOVWF   NUM_REM
    INCF    DELAY_VAR1, F
    GOTO    c20
p20:
    MOVF    DELAY_VAR1, W
    CALL    lcd_data
    MOVF    NUM_REM, W
    ADDLW   '0'
    CALL    lcd_data
    RETURN

delay_motor:
    MOVLW   10
    MOVWF   DELAY_VAR1
dm1:MOVLW   200
    MOVWF   DELAY_VAR2
dm2:DECFSZ  DELAY_VAR2, F
    GOTO    dm2
    DECFSZ  DELAY_VAR1, F
    GOTO    dm1
    RETURN

delay_short:
    MOVLW   50
    MOVWF   DELAY_VAR2
ds1:DECFSZ  DELAY_VAR2, F
    GOTO    ds1
    RETURN

delay_long:
    MOVLW   20
    MOVWF   DELAY_VAR1
dl1:MOVLW   250
    MOVWF   DELAY_VAR2
dl2:DECFSZ  DELAY_VAR2, F
    GOTO    dl2
    DECFSZ  DELAY_VAR1, F
    GOTO    dl1
    RETURN

    END