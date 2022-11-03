import FWCore.ParameterSet.Config as cms

from Configuration.StandardSequences.Eras import eras
process = cms.Process('TESTDQM', eras.Run3)
#process = cms.Process('TEST', eras.Run2_2018, eras.run2_miniAOD_devel)

from conditions import *

def SetConditions(process):
  # chose GT
  process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
#  process.GlobalTag = GlobalTag(process.GlobalTag, "112X_dataRun2_v6")
  process.GlobalTag = GlobalTag(process.GlobalTag, "auto:run3_data_prompt")

  # chose LHCInfo
  UseLHCInfoGT(process)
  #UseLHCInfoLocal(process)
  #UseLHCInfoDB(process, "frontier://FrontierProd/CMS_CONDITIONS", "LHCInfoEndFill_prompt_v2")

  # chose alignment
  UseAlignmentGT(process)
  #UseAlignmentLocal(process)
  #UseAlignmentFile(process, "sqlite_file:/afs/cern.ch/user/c/cmora/public/CTPPSDB/AlignmentSQlite/CTPPSRPRealAlignment_v13Jun19_v1.db", "PPSRPRealAlignment_v13Jun19")
  #UseAlignmentDB(process, "frontier://FrontierProd/CMS_CONDITIONS", "CTPPSRPAlignment_real_offline_v7")

  # chose optics
  UseOpticsGT(process)
  #UseOpticsLocal(process)
  #UseOpticsFile(process, "sqlite_file:/afs/cern.ch/user/w/wcarvalh/public/CTPPS/optical_functions/PPSOpticalFunctions_2016-2018_v9.db", "PPSOpticalFunctions_test")
  #UseOpticsDB(process, "frontier://FrontierProd/CMS_CONDITIONS", "PPSOpticalFunctions_offline_v6")

# minimum of logs
process.MessageLogger = cms.Service("MessageLogger",
  statistics = cms.untracked.vstring(),
  destinations = cms.untracked.vstring("cout"),
  cout = cms.untracked.PSet(
    threshold = cms.untracked.string("WARNING")
  )
)

# streamer data source
process.source = cms.Source("NewEventStreamFileReader",
    fileNames = cms.untracked.vstring(
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0001_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0002_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0003_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0004_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0005_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0006_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0007_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0008_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0009_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0010_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0011_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0012_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0013_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0014_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0015_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0016_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0017_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0018_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0019_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0020_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0021_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0022_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0023_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0024_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0025_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0026_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0027_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0028_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0029_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0030_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0031_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0032_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0033_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0034_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0035_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0036_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0037_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0038_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0039_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0040_streamA_StorageManager.dat",
      "file:/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/MiniDAQ/run361278/run361278_ls0041_streamA_StorageManager.dat",
    ),
    inputFileTransitionsEachEvent = cms.untracked.bool(True)
    #firstEvent = cms.untracked.uint64(10123456835)
)

process.raw = cms.EDAnalyzer("StreamThingAnalyzer",
    product_to_get = cms.string('m1')
)

process.maxEvents = cms.untracked.PSet(
  input = cms.untracked.int32(1000000)
)

# load default alignment settings
process.load("CalibPPS.ESProducers.ctppsAlignment_cff")

# raw-to-digi conversion
process.load("EventFilter.CTPPSRawToDigi.ctppsRawToDigi_cff")

# local RP reconstruction chain with standard settings
process.load("RecoPPS.Configuration.recoCTPPS_cff")

# define conditions
SetConditions(process)
CheckConditions()

## load DQM framework
process.load("DQM.Integration.config.environment_cfi")
process.dqmEnv.subSystemFolder = "CTPPS"
process.dqmEnv.eventInfoFolder = "EventInfo"
process.dqmSaver.path = ""
process.dqmSaver.tag = "CTPPS"

## CTPPS DQM modules
process.load("DQM.CTPPS.ctppsDQM_cff")

# RP ids
rpIds = cms.PSet(
  rp_45_F = cms.uint32(23),
  rp_45_N = cms.uint32(3),
  rp_56_N = cms.uint32(103),
  rp_56_F = cms.uint32(123)
)

# track distribution plotter
process.ctppsTrackDistributionPlotter = cms.EDAnalyzer("CTPPSTrackDistributionPlotter",
  tagTracks = cms.InputTag("ctppsLocalTrackLiteProducer"),

  rpId_45_F = rpIds.rp_45_F,
  rpId_45_N = rpIds.rp_45_N,
  rpId_56_N = rpIds.rp_56_N,
  rpId_56_F = rpIds.rp_56_F,

  outputFile = cms.string("PPS_tracks.root")
)
# processing sequences
process.path = cms.Path(
 process.raw
 * process.ctppsRawToDigi
 * process.recoCTPPS
#  process.ctppsTrackDistributionPlotter
 * process.ctppsDQMOnlineSource
 * process.ctppsDQMOnlineHarvest
)

process.end_path = cms.EndPath(
 process.dqmEnv +
 process.dqmSaver
)
