import FWCore.ParameterSet.Config as cms

process = cms.Process("TRANSFER")

import FWCore.Framework.test.cmsExceptionsFatal_cff
process.options = FWCore.Framework.test.cmsExceptionsFatal_cff.options
process.maxEvents = cms.untracked.PSet(
    input = cms.untracked.int32(1000000)
)

process.load("FWCore.MessageLogger.MessageLogger_cfi")

process.source = cms.Source("NewEventStreamFileReader",
    fileNames = cms.untracked.vstring(
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0001_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0002_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0003_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0004_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0005_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0006_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0007_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0008_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0009_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0010_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0011_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0012_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0013_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0014_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0015_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0016_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0017_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0018_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0019_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0020_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0021_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0022_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0023_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0024_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0025_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0026_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0027_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0028_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0029_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0030_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0031_streamPhysicsZeroBias0_StorageManager.dat",
        "file:/eos/cms/store/t0streamer/Data/PhysicsZeroBias0/000/352/929/run352929_ls0032_streamPhysicsZeroBias0_StorageManager.dat",
    ),
    inputFileTransitionsEachEvent = cms.untracked.bool(True)
    #firstEvent = cms.untracked.uint64(10123456835)
)

process.a1 = cms.EDAnalyzer("StreamThingAnalyzer",
    product_to_get = cms.string('m1')
)

process.out = cms.OutputModule("PoolOutputModule",
    fileName = cms.untracked.string('/eos/project-c/ctpps/subsystems/Pixel/Commissioning_2022/Global/Run_352929/PPS_RAW.root')
)

process.end = cms.EndPath(process.a1*process.out)
