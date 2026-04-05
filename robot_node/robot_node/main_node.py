import rclpy
import time
import pyttsx3
import re

from rclpy.node import Node
from sensor_msgs.msg import Range
from std_msgs.msg import String

from adafruit_servokit import ServoKit
from gpiozero import DistanceSensor



class RobotNode(Node):
    def __init__(self):
        super().__init__('robot_main_node')

        # Setup publishers and subscribers
        self.ping_publisher = self.create_publisher(
            Range,
            '/bracket/ping',
            5
        )
        self.command_ack_publisher = self.create_publisher(
            String,
            '/bracket/command_ack',
            5
        )
        self.command_subscription = self.create_subscription(
            String, 
            "/bracket/command", 
            self.command_callback, 
            5
        )

        # Setup the ping sensor, servo kit and tts engine
        self.ultrasonic = DistanceSensor(echo=24, trigger=23)
        self.servo_kit = ServoKit(channels=16)
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('volume', 1.0)

        # Start publishing pings
        self.timer_period = 1.0
        self.timer = self.create_timer(self.timer_period, self.ping_callback)
        self.increment = 0

        self.pan_home()

        self.tts_engine.say("Hi, I'm Bracket!  My node has finished initialization.")
        self.tts_engine.runAndWait()
        

    def command_callback(self, msg: String):
        '''
        Received a command, act on it and return an acknowledgement.
        '''
        completed_cmd = "incomplete"

        if "forward" in msg.data:
            self.drive_forward()

            completed_cmd = "forward"
        elif "backward" in msg.data:
            self.drive_backward()

            completed_cmd = "backward"
        elif "right" in msg.data:
            self.turn_right()

            completed_cmd = "right"
        elif "left" in msg.data:
            self.turn_left()

            completed_cmd = "left"
        elif "help" in msg.data:
            cleaned_msg = msg.data.replace("help", "", 1)
            cleaned_msg = re.sub(r'\W+', ' ', cleaned_msg)
            self.tts_engine.say(cleaned_msg)
            self.tts_engine.runAndWait()

            completed_cmd = "help"
        elif "init" in msg.data:
            self.tts_engine.say("Received initialization signal from command node.")
            self.tts_engine.runAndWait()

            completed_cmd = "init"
        elif "talk" in msg.data:
            cleaned_msg = msg.data.replace("talk", "", 1)
            cleaned_msg = re.sub(r'\W+', ' ', cleaned_msg)
            self.tts_engine.say(cleaned_msg)
            self.tts_engine.runAndWait()

            completed_cmd = "talk"

        ack = String()
        ack.data = completed_cmd
        self.get_logger().info(f"Sending ack for: {completed_cmd}")
        self.command_ack_publisher.publish(ack)

    def ping_callback(self):
        '''
        Read the ping sensor then publish its value.
        '''
        range = Range()
        range.radiation_type = 0
        range.range = self.ultrasonic.distance

        self.get_logger().info(f"Sending ping: {self.ultrasonic.distance}")

        self.ping_publisher.publish(range)
        self.increment += 1

    # region SERVOS

    # Servo 0 - left, forward is -1
    # Servo 1 - right, forward is 1
    # Servo 2 - pan servo, 20 is good home
    def drive_forward(self):
        self.servo_kit.continuous_servo[0].throttle = -1
        self.servo_kit.continuous_servo[1].throttle = 1
        
        time.sleep(.5)

        self.servo_kit.continuous_servo[0].throttle = 0
        self.servo_kit.continuous_servo[1].throttle = 0
    
    def drive_backward(self):
        self.servo_kit.continuous_servo[0].throttle = 1
        self.servo_kit.continuous_servo[1].throttle = -1
        
        time.sleep(.5)

        self.servo_kit.continuous_servo[0].throttle = 0
        self.servo_kit.continuous_servo[1].throttle = 0

    def turn_right(self):
        self.servo_kit.continuous_servo[0].throttle = -1
        self.servo_kit.continuous_servo[1].throttle = -1
        
        time.sleep(.5)

        self.servo_kit.continuous_servo[0].throttle = 0
        self.servo_kit.continuous_servo[1].throttle = 0

    def turn_left(self):
        self.servo_kit.continuous_servo[0].throttle = 1
        self.servo_kit.continuous_servo[1].throttle = 1
        
        time.sleep(.5)

        self.servo_kit.continuous_servo[0].throttle = 0
        self.servo_kit.continuous_servo[1].throttle = 0

    def pan_home(self):
        self.servo_kit.servo[2].angle = 20

    # endregion

def main(args=None):
    try:
        rclpy.init(args=args)
        robot_node = RobotNode()
        rclpy.spin(robot_node)
    except KeyboardInterrupt:
        robot_node.destroy_node()
        rclpy.shutdown()
    except Exception as e:
        print(e)