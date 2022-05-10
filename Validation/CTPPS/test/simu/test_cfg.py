import FWCore.ParameterSet.Config as cms

from Configuration.Eras.Era_Run2_2017_cff import *
process = cms.Process('CTPPSTest', Run2_2017)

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
  input = cms.untracked.int32(1000)
)

from RecoPPS.ProtonReconstruction.ctppsProtons_cff import *
process.load("RecoPPS.ProtonReconstruction.ctppsProtons_cff")

process.rpIds = cms.PSet(
  rp_45_F = cms.uint32(23),
  rp_45_N = cms.uint32(3),
  rp_56_N = cms.uint32(103),
  rp_56_F = cms.uint32(123)
)

# track distribution plotter
process.ctppsTrackDistributionPlotter = cms.EDAnalyzer("CTPPSTrackDistributionPlotter",
  tagTracks = cms.InputTag("ctppsLocalTrackLiteProducer"),

  rpId_45_F = process.rpIds.rp_45_F,
  rpId_45_N = process.rpIds.rp_45_N,
  rpId_56_N = process.rpIds.rp_56_N,
  rpId_56_F = process.rpIds.rp_56_F,

  outputFile = cms.string("reco_2017_tracks.root")
)


process.output = cms.OutputModule("PoolOutputModule",
    fileName = cms.untracked.string("reco_2017_preTS2_protons.root"),
    outputCommands = cms.untracked.vstring("keep *_ctppsProtons_*_*","keep *_ctppsLocalTrackLiteProducer_*_*")
    # outputCommands = cms.untracked.vstring("keep *")
)

process.source = cms.Source("PoolSource",
    # replace 'myfile.root' with the source file you want to use
    fileNames = cms.untracked.vstring(
      "file:/afs/cern.ch/user/a/abellora/eosctpps/subsystems/Pixel/ReMiniAODSkimForEfficiencies/2017ReMiniAODSkimForEff_SingleEle_2017B/SingleElectron/ReMiniAODSkimForEff_SingleEle_2017B/201021_082238/0000/ReMiniAOD_SkimForEfficiency_1.root"
    ),
    skipBadFiles = cms.untracked.bool(True),
)

process.out = cms.EndPath(process.output)

# processing path
process.p = cms.Path(
    process.ctppsTrackDistributionPlotter
)