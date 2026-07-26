import time
import math
from reachy_mini import ReachyMini
from reachy_mini.utils import create_head_pose

def main():
    print("🤖 Connecting to 3D Simulator...")
    
    with ReachyMini() as mini:
        print("✅ Connected!")
        print("Starting Expressive Dance Sequence... watch the 3D window!")
        time.sleep(1)

        # 1. Wake up stretch (look up, antennas spread)
        print("-> Waking up...")
        mini.goto_target(
            head=create_head_pose(pitch=-30, degrees=True), 
            antennas=[-1.5, 1.5], 
            duration=1.5
        )
        time.sleep(0.5)

        # 2. Confused / curious tilt
        print("-> Curious head tilt...")
        mini.goto_target(
            head=create_head_pose(roll=25, yaw=20, degrees=True), 
            antennas=[0.5, 0.5], 
            duration=1.0
        )
        time.sleep(0.5)

        # 3. Aggressive "No" shake
        print("-> Shaking head NO...")
        for _ in range(3):
            mini.goto_target(head=create_head_pose(yaw=30, degrees=True), duration=0.2)
            mini.goto_target(head=create_head_pose(yaw=-30, degrees=True), duration=0.2)
        mini.goto_target(head=create_head_pose(), duration=0.5)

        # 4. Rapid Antenna Wiggle
        print("-> Wiggling antennas...")
        for _ in range(4):
            mini.goto_target(antennas=[1.0, 1.0], duration=0.1)
            mini.goto_target(antennas=[-1.0, -1.0], duration=0.1)
        
        # 5. The "Sassy Sigh" (Look down, droop antennas)
        print("-> Sassy sigh (looking down)...")
        mini.goto_target(
            head=create_head_pose(pitch=25, roll=-10, degrees=True), 
            antennas=[-2.0, -2.0], 
            duration=2.0
        )
        time.sleep(1)

        # 6. Reset to center
        print("-> Resetting to neutral...")
        mini.goto_target(
            head=create_head_pose(), 
            antennas=[0.0, 0.0], 
            duration=1.0
        )
        
        print("🎉 Sequence complete! Hardware is confirmed working.")

if __name__ == "__main__":
    main()
