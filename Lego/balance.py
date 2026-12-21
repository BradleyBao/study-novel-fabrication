"""
This code is intended to run in the Spike IDE instead of editors like VSCode.
If running in VSCode is needed, please import the library accordingly.
"""

from hub import motion_sensor, port
import runloop, motor, time, math

WHEEL_L = port.A
WHEEL_R = port.B
MOTOR_SIGN = -1.0    # 唯一需要测试的方向

KP = 1200.0
KD = 40.0
KI = 0.0
K_SPEED = 0.0
ANGLE_OFFSET = 0.0
MIN_PWM = 400
BOOST_ANGLE = 3.0
KP_BOOST = 800.0
FULL_ANGLE = 4.0

def drive(u):
    pwm = int(max(-10000, min(10000, MOTOR_SIGN * u)))
    motor.set_duty_cycle(WHEEL_L, pwm)
    motor.set_duty_cycle(WHEEL_R, -pwm)

def stop():
    motor.stop(WHEEL_L)
    motor.stop(WHEEL_R)

def acc_angle():
    a = motion_sensor.acceleration(False)
    return math.degrees(math.atan2(-a[0], a[2]))

def gyro():
    return motion_sensor.angular_velocity(False)[1] / 10.0

def wrap(x):
    return (x + 180) % 360 - 180

async def calibrate():
    while True:
        print("扶到平衡点，保持不动")
        await runloop.sleep_ms(1500)
        first = acc_angle()
        diff = 0.0
        rates = []
        for _ in range(100):
            diff += wrap(acc_angle() - first)
            rates.append(gyro())
            await runloop.sleep_ms(10)
        if max(rates) - min(rates) < 8.0:
            target = wrap(first + diff / 100 + ANGLE_OFFSET)
            print("开始平衡, target =", target)
            # return target, sum(rates) / 100
            return 0, sum(rates) / 100
        print("晃动太大，重来")

async def balance(target, bias):
    error = 0.0
    integral = 0.0
    last = time.ticks_ms()
    while abs(error) < 40:
        now = time.ticks_ms()
        dt = time.ticks_diff(now, last) / 1000.0
        last = now

        rate = gyro() - bias
        error += rate * dt
        error += 0.01 * wrap(acc_angle() - target - error)
        integral = max(-5.0, min(5.0, integral + error * dt))
        speed = MOTOR_SIGN * (motor.velocity(WHEEL_L)
                            - motor.velocity(WHEEL_R)) / 2

        u = KP * error + KI * integral + KD * rate + K_SPEED * speed
        u += MIN_PWM * max(-1.0, min(1.0, u / 1000))

        # More than 2 degrees
        if abs(error) > BOOST_ANGLE:
            u += math.copysign(KP_BOOST * (abs(error) - BOOST_ANGLE), error)

        # More than 4 degrees
        if abs(error) > FULL_ANGLE and error * rate > 0:
            u = math.copysign(10000, error)

        drive(u)
        await runloop.sleep_ms(5)

async def main():
    try:
        print("电机测试")
        drive(3000)
        await runloop.sleep_ms(500)
        stop()
        while True:
            target, bias = await calibrate()
            await balance(target, bias)
            stop()
            print("倒了，重新扶好")
    finally:
        stop()

runloop.run(main())