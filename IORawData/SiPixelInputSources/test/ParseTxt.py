import sys
from pprint import pprint

class ROC():
	"""
	Defines a ROC
	"""
	def __init__(self,arm=-1,station=-1,rpNumber=-1,plane=-1,roc=-1):
		self.arm = arm
		self.station = station
		self.rpNumber = rpNumber
		self.plane = plane
		self.roc = roc
	
	def __repr__(self):
		return "ROC()"
	
	def __str__(self):
		return "Arm{}_Station{}_Rp{}_Plane{}_ROC{}".format(self.arm,self.station,self.rpNumber,self.plane,self.roc)
	
	def fromRptag(self,name):
		splitname = name.strip().split(sep="_")
		self.arm = splitname[0][-1]
		self.station = splitname[1][-1]
		self.rpNumber = splitname[2][-1]
		self.plane = splitname[3][-1]
		self.roc = splitname[4][-1]
	
	def fromChannel(self,channel,rocmod):
		"""
		Works with the POS nametranslation number 523,
		being used the 23/07/2021
		"""
		channel = int(channel)
		self.rpNumber = 3
		channelStartAt1 = 0	
		if channel < 25:
			self.arm = "56"
			if channel < 13:
				self.station = "0"
				channelStartAt1 = channel
			else:
				self.station = "2"
				channelStartAt1 = channel - 12
		else:
			self.arm = "45"
			if channel < 37:
				self.station = "0"
				channelStartAt1 = channel - 24
			else:
				self.station = "2"
				channelStartAt1 = channel - 36
		self.plane = 6 - (channelStartAt1//2 + channelStartAt1%2)
		if (channelStartAt1%2) == 0:
			self.roc = 4
		else:
			self.roc = 0
		self.roc += rocmod


def parseTxt(run,events,outputType=""):

	nHitsPerROC_run = {} # contains the number of hits per roc per event
	hitsPerROC_run = {} # contains the col,row,adc per roc per event

	with open('Run'+run+'_dumpBinary.txt','r') as f:
		parsedEvents = 0
		roc = ROC()
		for line in f:
			if ("Header" in line) and ("event" in line):
				# runs for each event
				if parsedEvents != 0:
					nHitsPerROC_run[parsedEvents] = nHitsPerROC_event
					hitsPerROC_run[parsedEvents] = hitsPerROC_event
				parsedEvents += 1
				nHitsPerROC_event = {}
				hitsPerROC_event = {}
			if line.startswith("data"):
				splitline = line.split()
				channel = int(splitline[3])
				rocmod = int(splitline[5])
				roc.fromChannel(channel,rocmod)
				col = int(splitline[11])
				row = int(splitline[13])
				adc = int(splitline[15])
				try:
					nHitsPerROC_event[str(roc)] += 1
					hitsPerROC_event[str(roc)].append([col,row,adc])
				except:
					nHitsPerROC_event[str(roc)] = 0
					hitsPerROC_event[str(roc)] = []
			# Stop when reaching the required events
			if parsedEvents > int(events):
				break

	totals = {}
	for event in nHitsPerROC_run.values():
		for roctag in event:
			try:
				totals[roctag] += event[roctag]
			except:
				totals[roctag] = 0

	if outputType.lower() == "hits":
		for nEvent,hitdict in hitsPerROC_run.items():
			print("Event",nEvent)
			for roctag,hits in hitdict.items():
				print("\t ROC "+roctag)
				for hit in hits:
					print("\t\t Hit \tCOL",hit[0],"\tROW",hit[1],"\tADC",hit[2])

	elif outputType.lower() == "eventsummary":
		for nEvent,nHitdict in nHitsPerROC_run.items():
			print("Event",nEvent)
			for roctag,nHits in nHitdict.items():
				print("\tROC "+roctag+":", nHits, "\thits found")

	elif outputType.lower() == "totals":
		for roctag,nHits in totals.items():
			print("ROC "+roctag+":\t", nHits, "\ttotal hits found")
	else:
		print("Add third argument to select output:")
		print("hits -> col row adc for each ROC per event")
		print("eventSummary -> number of hits for each ROC per event")
		print("totals -> total number of hits for each ROC")

if __name__ == '__main__':
	parseTxt(*sys.argv[1:])
