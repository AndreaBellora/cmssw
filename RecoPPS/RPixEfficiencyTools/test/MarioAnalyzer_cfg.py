import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from FWCore.PythonUtilities.LumiList import LumiList

options = VarParsing('analysis')  # provides inputFiles, inputFiles_load, maxEvents
options.register('runNumber', 297050, VarParsing.multiplicity.singleton,
                 VarParsing.varType.int, 'Run to analyse')
options.register('jsonFile',
                 '/eos/project-c/ctpps/Operations/DataExternalConditions/2017/combined_RPIN_CMS_EraB_150.json',
                 VarParsing.multiplicity.singleton, VarParsing.varType.string, 'Certification JSON')
options.register('histFile', 'Hitmaps_run297050.root', VarParsing.multiplicity.singleton,
                 VarParsing.varType.string, 'Output ROOT file')
options.register('fileList', 'inputfiles_run297050.txt', VarParsing.multiplicity.singleton,
                 VarParsing.varType.string, 'Text file with one LFN per line')
options.register('redirector', 'root://cms-xrd-global.cern.ch/', VarParsing.multiplicity.singleton,
                 VarParsing.varType.string, 'xrootd prefix added to /store/ LFNs')
options.register('scaleFactor', 1.0, VarParsing.multiplicity.singleton,
                 VarParsing.varType.float,
                 'Histogram scale factor, e.g. total_year_rec_lumi / run_hlt_rec_lumi')
options.register('reRecoHits', False, VarParsing.multiplicity.singleton,
                 VarParsing.varType.bool,
                 'Re-run pixel clusters + rechits from the AOD digis (False: use the AOD rechits)')
options.register('globalTag', '170X_dataRun2_v2', VarParsing.multiplicity.singleton,
                 VarParsing.varType.string, 'Global tag (gain calibrations, analysis masks)')
options.register('printTracks', False, VarParsing.multiplicity.singleton,
                 VarParsing.varType.bool, 'Print pixel/strip local tracks (needs their AOD collections)')
options.register('useGeometry', True, VarParsing.multiplicity.singleton,
                 VarParsing.varType.bool,
                 'Also fill hitmaps in the global frame (real geometry = DB geometry + alignment from the GT)')
options.parseArguments()

# inputFiles=... on the command line takes precedence over the list file
inputFiles = list(options.inputFiles)
if not inputFiles:
    with open(options.fileList) as f:
        inputFiles = [line.strip() for line in f if line.strip() and not line.startswith('#')]
if not inputFiles:
    raise RuntimeError('No input files in %s' % options.fileList)
inputFiles = [options.redirector + name if name.startswith('/store/') else name
              for name in inputFiles]

# Keep only the requested run from the JSON
run = str(options.runNumber)
certified = LumiList(filename=options.jsonFile).getCompactList()
if run not in certified:
    raise RuntimeError('Run %s is not in %s' % (run, options.jsonFile))
lumisToProcess = LumiList(compactList={run: certified[run]}).getVLuminosityBlockRange()

from Configuration.Eras.Era_Run2_2017_cff import Run2_2017
process = cms.Process('Demo', Run2_2017)  # 2017 era: Run2 pixel topology and conditions

process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 1000

process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, options.globalTag, '')

# Real geometry: ideal geometry from the DB + alignment corrections from the GT
process.load('Geometry.VeryForwardGeometry.geometryRPFromDB_cfi')

process.options.wantSummary = True
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(options.maxEvents))

# Read only what the job uses; everything else in the AOD is dropped on input.
keep = ['drop *',
        'keep *_TriggerResults_*_HLT',          # HLT_ZeroBias filter
        'keep *_ctpps*_*_*']           # input of the re-reconstruction
if not options.reRecoHits:
    keep.append('keep *_ctppsPixelRecHits_*_*')
if options.printTracks:
    keep += ['keep *_ctppsPixelLocalTracks_*_*', 'keep *_totemRPLocalTrackFitter_*_*']

process.source = cms.Source('PoolSource',
    # inputCommands=cms.untracked.vstring(*keep),
    fileNames=cms.untracked.vstring(*inputFiles),
    lumisToProcess=lumisToProcess,  # run + JSON selection
)

from HLTrigger.HLTfilters.hltHighLevel_cfi import hltHighLevel
process.hltZeroBias = hltHighLevel.clone(
    TriggerResultsTag=('TriggerResults', '', 'HLT'),
    HLTPaths=['HLT_ZeroBias_v*'],
    throw=True,  # fail loudly if the path is not in the menu
)

# Re-reconstruction of the pixel rechits from the digis stored in the AOD:
# digis -> clusters -> rechits. The new products have the same labels as the AOD
# ones, so the analyzer asks for them with this process name explicitly.
process.load('CalibPPS.ESProducers.ppsTopology_cff')  # pixel topology (Run2, via era modifier)
from RecoPPS.Local.ctppsPixelLocalReconstruction_cff import ctppsPixelClusters, ctppsPixelRecHits
process.ctppsPixelClusters = ctppsPixelClusters.clone(tag='ctppsPixelDigis')
process.ctppsPixelRecHits = ctppsPixelRecHits.clone(RPixClusterTag='ctppsPixelClusters')
process.reRecoPixelHits = cms.Sequence(process.ctppsPixelClusters * process.ctppsPixelRecHits)

rechitTag = cms.InputTag('ctppsPixelRecHits', '', process.name_()) if options.reRecoHits \
    else cms.InputTag('ctppsPixelRecHits')

process.demo = cms.EDAnalyzer('MarioAnalyzer',
    pixelRecHits=rechitTag,
    pixelTracks=cms.InputTag('ctppsPixelLocalTracks'),
    stripTracks=cms.InputTag('totemRPLocalTrackFitter'),
    outputFileName=cms.untracked.string(options.histFile),
    printTracks=cms.untracked.bool(options.printTracks),
    useGeometry=cms.untracked.bool(options.useGeometry),
    scaleFactor=cms.untracked.double(options.scaleFactor),
)

if options.reRecoHits:
    process.p = cms.Path(process.hltZeroBias * process.reRecoPixelHits * process.demo)
else:
    process.p = cms.Path(process.hltZeroBias * process.demo)