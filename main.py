#################
# IMPORTS
#################

from asyncio.windows_events import NULL
from os import system, name
from importlib.resources import contents
import urllib.request
import xml.etree.ElementTree as ET
from xml.etree.ElementTree import ElementTree
from random import randint
from datetime import datetime
import time
import json


#################
# CONFIG
#################

apiUrl = 'https://eyes.nasa.gov/dsn/data/dsn.xml'
starttime = time.time()
delayTime = 5.0
spacecraftJson = './data/spacecraftNames.json'
jpl_only = False


#################
# FUNCTIONS
#################

# Function for cross-system terminal clear
def clear():
 
    # For windows
    if name == 'nt':
        _ = system('cls')
 
    # For mac and linux(here, os.name is 'posix')
    else:
        _ = system('clear')

# Function to return a random integer
def random_with_N_digits(n):
    range_start = 10**(n-1)
    range_end = (10**n)-1
    return randint(range_start, range_end)


#################
# UTIL VARIABLES
#################

# Define symbols
symbols = {
    'location':     '\u06DE',
    'arrowDown':    '\u2193',
    'arrowUp':      '\u2191',
    'dish':         '>',
    'question':     '\u2753'
}

# Load spacecraft data
with open(spacecraftJson) as f:
    spacecraft = json.load(f)


#################
# SETUP
#################

# Clear terminal
clear()

# Boot message
print('BEGIN PROGRAM')
time.sleep(0.5)
print('.')
time.sleep(0.5)
print('.')
time.sleep(0.5)
print('.')
time.sleep(0.5)
print('.')
time.sleep(0.5)
print('.')
time.sleep(0.5)
clear()


#################
# LOOP
#################

while True:

    # Create random int as cache buster
    randomInt = random_with_N_digits(10)
    print('Cache buster:', randomInt)

    # Get data
    url = apiUrl + '?r=' + str(randomInt)

    try:
        print(url)
        contents = urllib.request.urlopen(url).read()
        doc = ET.fromstring(contents)
        root = ET.fromstring(contents)
        tree = ElementTree()
        tree = ET.ElementTree(doc)

        # Find timestamp of XML data
        xmlTimestamp = root.find('timestamp').text
        print(xmlTimestamp)
        requestDatetime = int(xmlTimestamp) // 1000
        
        # utcRequestTime = datetime.utcfromtimestamp(requestDatetime)
        # print(utcRequestTime)
        # localRequestTime = utcRequestTime.astimezone()


        # Display timestamp in human-readable UTC datetime
        print(datetime.utcfromtimestamp(requestDatetime).strftime('%Y-%m-%d %H:%M:%S'), 'UTC')

        # Loop XML elements
        for child in root:
            # Show all attributes
            # print('--', child.tag, child.attrib)

            if child.tag == 'station':

                if jpl_only == True:
                    if child.attrib['name'] != 'gdscc':
                        break

                print()
                print('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━')
                print(symbols['location'], 'STATION:', child.attrib['friendlyName'])
                print('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━')

            if child.tag == 'dish':
                print()
                print(symbols['dish'], 'Dish:', child.attrib['name'])

                # Show dish target
                for grandchild in child:
                    if grandchild.tag == 'target':
                        targetId = grandchild.attrib['name']
                        target = spacecraft.get(targetId, targetId)
                        print('  Target:', target)

                targetElements = child.findall('target')
                if not targetElements:
                    print('  Target: None')


                # Check signals
                downSignalElements = child.findall('downSignal')
                upSignalElements = child.findall('upSignal')
                if not downSignalElements and not upSignalElements:
                    print('  (no signals)')
                else:
                    hasDataSignal = False
                    for signal in downSignalElements:
                        if signal.get('signalType') == 'data':
                            hasDataSignal = True
                    for signal in upSignalElements:
                        if signal.get('signalType') == 'data':
                            hasDataSignal = True
                    if hasDataSignal == False:
                        print('  (no data signal)')

                # Show dish signals
                for grandchild in child:
                    if grandchild.tag == 'downSignal' or grandchild.tag == 'upSignal':
                        signalType = grandchild.attrib.get('signalType', 'Unknown')

                        # Do not show if not a data signal
                        if signalType != 'data':
                            # print()
                            # print('  Signal Type:', signalType)
                            continue

                        if grandchild.tag == 'downSignal':
                            signalDirection = '[' + symbols['arrowDown'] + ']' + ' Downlink'
                        elif grandchild.tag == 'upSignal':
                            signalDirection = '[' + symbols['arrowUp'] + ']' + ' Uplink  '
                        else:
                            signalDirection = symbols['question'] + ' Signal direction unknown'

                        print(' ', signalDirection, end=' - ')
                        

                        if signalType == 'data':
            
                            for key, value in grandchild.attrib.items():

                                # Skip signal type data
                                if key != 'dataRate' and key != 'spacecraft' and key != 'spacecraftId':
                                    continue


                                if key == 'dataRate':

                                    if value == '':
                                        print("No rate found")
                                        break

                                    value = float(value)
                                    unit = 'b'
                                    rate = value

                                    if value > 1000:
                                        value > 1000
                                        rate = float(value) / 1000
                                        unit = 'kb'

                                    if value > 1000000:
                                        rate = float(value) / 1000000
                                        unit = 'Mb'
                                    
                                    print('Rate:', str(rate), unit + '/s')

                                if not value:
                                    value = 'n/a'
                                
                                # show all attributes
                                # print('---', key, '->', value)

                print()
                print('---------------------------------------')


            tree.write('./xml_archive/dsn_' + str(requestDatetime) + '.xml', encoding='utf-8', xml_declaration=True)
    
    except Exception as e:
        print('Could not connect.')
        print(e)
        print('Retrying...')

    finally:
        # Delay for [delayTime] seconds
        print ('Start:  ', starttime)
        print ('Now:    ', time.time())
        print('Delay:  ', delayTime)
        print ('Delta:  ', (time.time() - starttime) % delayTime)
        print('Waiting:', delayTime - ((time.time() - starttime) % delayTime), 'seconds')
        time.sleep(delayTime - ((time.time() - starttime) % delayTime))

        clear()