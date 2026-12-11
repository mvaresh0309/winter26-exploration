#! /usr/bin/env python3

import rclpy
from rclpy.node import Node

from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

topic_send = '/turtle1/cmd_vel'  # Topic that I will be publishing the linear and angular vel components to
topic_read = '/turtle1/pose'     # Topic that I will constantly be reading from like a feedback loop

# Size of rectangle is going to be 4 Length and 3 width units

# Creating a global control velocity that can be accessed in all functions
controlVel = Twist()

state = 'REST'
i = 0
k = 0
current_pose = None
initialPose = None


def pose_callback(msg):
    global current_pose, initialPose, i
    current_pose = msg
    i = i + 1
    if i == 1:
        initialPose = msg


def main(args=None):
    rclpy.init(args=args)

    turtle = Node('my_turtle')  # Creating a turtle node

    subscriber = turtle.create_subscription(Pose, topic_read, pose_callback, 10)
    publisher = turtle.create_publisher(Twist, topic_send, 10)

    def control_loop():
        global state, k

        # Wait until the first pose message arrives
        if initialPose is None:
            return

        target_down = initialPose.theta - 1.5708
        target_up = initialPose.theta + 1.5708
        if target_down < -3.1416:
            target_down += 6.2832
        if target_up > 3.1416:
            target_up -= 6.2832

        if state == 'REST':
            controlVel.linear.x = 0.5
            if k == 3:
                state = 'DONE'
                controlVel.linear.x = 0.0
            else:
                state = 'MOVEF'
        else:
            if state == 'MOVEF':
                if abs(current_pose.x - (initialPose.x + 4)) < 0.02:
                    state = 'TURNACW'
                    controlVel.linear.x = 0.0
                else:
                    controlVel.linear.x = 0.5
                    controlVel.linear.y = 0.0
                    controlVel.angular.z = 0.0

            elif state == 'MOVEB':
                if abs(current_pose.x - initialPose.x) < 0.02:
                    state = 'TURNACW'
                    controlVel.linear.x = 0.0
                else:
                    controlVel.linear.x = 0.5
                    controlVel.linear.y = 0.0
                    controlVel.angular.z = 0.0

            elif state == 'TURNACW':
                if k == 0 and abs(current_pose.theta - target_up) < 0.005:
                    k = 1
                    state = 'MOVEUP'
                    controlVel.angular.z = 0.0
                elif k == 1 and abs(abs(current_pose.theta) - 3.1416) < 0.005:
                    k = 2
                    state = 'MOVEB'
                    controlVel.angular.z = 0.0
                elif k == 2 and abs(current_pose.theta - target_down) < 0.005:
                    k = 3
                    state = 'MOVEDOWN'
                    controlVel.angular.z = 0.0
                else:
                    controlVel.angular.z = 0.25

            elif state == 'MOVEUP':
                if abs(current_pose.y - (initialPose.y + 3)) < 0.02:
                    state = 'TURNACW'
                    controlVel.linear.x = 0.0
                else:
                    controlVel.linear.x = 0.5
                    controlVel.linear.y = 0.0
                    controlVel.angular.z = 0.0

            elif state == 'MOVEDOWN':
                if abs(current_pose.y - initialPose.y) < 0.02:
                    state = 'REST'
                    controlVel.linear.x = 0.0
                else:
                    controlVel.linear.x = 0.5
                    controlVel.linear.y = 0.0
                    controlVel.angular.z = 0.0

            elif state == 'DONE':
                controlVel.linear.x = 0.0
                controlVel.angular.z = 0.0

        publisher.publish(controlVel)

    timer = turtle.create_timer(0.02, control_loop)
    rclpy.spin(turtle)

    turtle.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
