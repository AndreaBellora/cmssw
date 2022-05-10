import FWCore.ParameterSet.Config as cms

from Configuration.Eras.Era_Run2_2018_cff import *
process = cms.Process('CTPPSTest', Run2_2018)

# load config
import Validation.CTPPS.simu_config.year_2018_cff as config
process.load("Validation.CTPPS.simu_config.year_2018_cff")

# minimal logger settings
process.MessageLogger = cms.Service("MessageLogger",
  statistics = cms.untracked.vstring(),
  destinations = cms.untracked.vstring('cout'),
  cout = cms.untracked.PSet(
    threshold = cms.untracked.string('WARNING')
  )
)

# number of events
process.maxEvents = cms.untracked.PSet(
  input = cms.untracked.int32(1000000)
)

# LHCInfo plotter
process.load("Validation.CTPPS.ctppsLHCInfoPlotter_cfi")
process.ctppsLHCInfoPlotter.outputFile = "simu_2018_lhcInfo.root"

# track distribution plotter
process.ctppsTrackDistributionPlotter = cms.EDAnalyzer("CTPPSTrackDistributionPlotter",
  tagTracks = cms.InputTag("ctppsLocalTrackLiteProducer"),

  rpId_45_F = process.rpIds.rp_45_F,
  rpId_45_N = process.rpIds.rp_45_N,
  rpId_56_N = process.rpIds.rp_56_N,
  rpId_56_F = process.rpIds.rp_56_F,

  outputFile = cms.string("simu_2018_tracks.root")
)

# reconstruction plotter
process.ctppsProtonReconstructionPlotter = cms.EDAnalyzer("CTPPSProtonReconstructionPlotter",
  tagTracks = cms.InputTag("ctppsLocalTrackLiteProducer"),
  tagRecoProtonsSingleRP = cms.InputTag("ctppsProtons", "singleRP"),
  tagRecoProtonsMultiRP = cms.InputTag("ctppsProtons", "multiRP"),

  rpId_45_F = process.rpIds.rp_45_F,
  rpId_45_N = process.rpIds.rp_45_N,
  rpId_56_N = process.rpIds.rp_56_N,
  rpId_56_F = process.rpIds.rp_56_F,

  association_cuts_45 = process.ctppsProtons.association_cuts_45,
  association_cuts_56 = process.ctppsProtons.association_cuts_56,

  outputFile = cms.string("simu_2018_preTS1_protons.root")
)

process.output = cms.OutputModule("PoolOutputModule",
    fileName = cms.untracked.string("simu_2018_preTS1_protons.root"),
    outputCommands = cms.untracked.vstring("keep *_ctppsProtons_*_*","keep *_ctppsLocalTrackLiteProducer_*_*")
)

process.out = cms.EndPath(process.output)

# processing path
process.p = cms.Path(
  process.generator
  * process.beamDivergenceVtxGenerator
  * process.ctppsDirectProtonSimulation

  * process.reco_local
  * process.ctppsProtons

  # * process.ctppsLHCInfoPlotter
  # * process.ctppsTrackDistributionPlotter
  # * process.ctppsProtonReconstructionPlotter
)