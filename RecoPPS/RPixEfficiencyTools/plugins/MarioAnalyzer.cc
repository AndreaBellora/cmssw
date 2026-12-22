// -*- C++ -*-
// Package: RecoPPS/RPixEfficiencyTools
// Class:   MarioAnalyzer
// PPS pixel hit maps. Original author: Andrea Bellora (2019).
// Ported to CMSSW_17_0.

#include <map>
#include <memory>
#include <string>

#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/EventSetup.h"
#include "FWCore/Framework/interface/Frameworkfwd.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/Framework/interface/one/EDAnalyzer.h"
#include "FWCore/MessageLogger/interface/MessageLogger.h"
#include "FWCore/ParameterSet/interface/ConfigurationDescriptions.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/ParameterSet/interface/ParameterSetDescription.h"

#include "FWCore/Utilities/interface/ESGetToken.h"

#include "DataFormats/Common/interface/DetSetVector.h"
#include "DataFormats/CTPPSDetId/interface/CTPPSDetId.h"
#include "DataFormats/CTPPSDetId/interface/CTPPSPixelDetId.h"
#include "DataFormats/CTPPSReco/interface/CTPPSPixelLocalTrack.h"
#include "DataFormats/CTPPSReco/interface/CTPPSPixelRecHit.h"
#include "DataFormats/CTPPSReco/interface/TotemRPLocalTrack.h"

#include "Geometry/Records/interface/VeryForwardRealGeometryRecord.h"
#include "Geometry/VeryForwardGeometryBuilder/interface/CTPPSGeometry.h"

#include <TFile.h>
#include <TH1D.h>
#include <TH2D.h>
#include <TParameter.h>
#include <TString.h>

class MarioAnalyzer : public edm::one::EDAnalyzer<edm::one::SharedResources> {
public:
  explicit MarioAnalyzer(const edm::ParameterSet &);
  static void fillDescriptions(edm::ConfigurationDescriptions &);

private:
  void beginJob() override;
  void analyze(const edm::Event &, const edm::EventSetup &) override;
  void endJob() override;

  const edm::EDGetTokenT<edm::DetSetVector<CTPPSPixelRecHit>> pixelRecHitToken_;
  const edm::EDGetTokenT<edm::DetSetVector<CTPPSPixelLocalTrack>> pixelTrackToken_;
  const edm::EDGetTokenT<edm::DetSetVector<TotemRPLocalTrack>> stripTrackToken_;
  const std::string outputFileName_;
  const bool printTracks_;
  const double scaleFactor_;
  const bool useGeometry_;
  edm::ESGetToken<CTPPSGeometry, VeryForwardRealGeometryRecord> geometryToken_;

  std::map<CTPPSPixelDetId, std::unique_ptr<TH2D>> h2Hitmap_;
  std::map<CTPPSPixelDetId, std::unique_ptr<TH2D>> h2HitmapGlobal_;
  std::unique_ptr<TH1D> h1Events_;

  // 1./pixel area in cm^2, used to normalise hitmaps to the number of events. The pixel area is 0.15 mm x cos(18.4 deg) x 0.1 mm.
  const double hit_weight_ = 1. / (0.015 * std::cos(18.4 * M_PI / 180.) * 0.01);
};

MarioAnalyzer::MarioAnalyzer(const edm::ParameterSet &iConfig)
    : pixelRecHitToken_(consumes(iConfig.getParameter<edm::InputTag>("pixelRecHits"))),
      pixelTrackToken_(consumes(iConfig.getParameter<edm::InputTag>("pixelTracks"))),
      stripTrackToken_(consumes(iConfig.getParameter<edm::InputTag>("stripTracks"))),
      outputFileName_(iConfig.getUntrackedParameter<std::string>("outputFileName")),
      printTracks_(iConfig.getUntrackedParameter<bool>("printTracks")),
      scaleFactor_(iConfig.getUntrackedParameter<double>("scaleFactor")),
      useGeometry_(iConfig.getUntrackedParameter<bool>("useGeometry")) {
  usesResource("TFileService");
  if (useGeometry_)
    geometryToken_ = esConsumes();
}

void MarioAnalyzer::beginJob() {
  h1Events_ = std::make_unique<TH1D>("h1Events", "Selected events;;events", 1, 0., 1.);
  h1Events_->SetDirectory(nullptr);
  h1Events_->Sumw2();
}

void MarioAnalyzer::analyze(const edm::Event &iEvent, const edm::EventSetup &iSetup) {
  h1Events_->Fill(0.5);

  const CTPPSGeometry *geometry = useGeometry_ ? &iSetup.getData(geometryToken_) : nullptr;

  for (const auto &planeHits : iEvent.get(pixelRecHitToken_)) {
    const CTPPSPixelDetId planeId(planeHits.detId());
    auto &histo = h2Hitmap_[planeId];
    if (!histo) {
      const TString name = Form("h2Hitmap_arm%u_st%u_rp%u_pl%u",
                                planeId.arm(), planeId.station(), planeId.rp(), planeId.plane());
      // Horizontal axis is local y, vertical axis is local x.
      // Bin widths are 0.15 mm (y) and 0.1 mm (x).
      histo = std::make_unique<TH2D>(name, name + ";Local x [mm];Local y [mm]; #Phi [p/cm^{2}]", 180, -13.5, 13.5, 180, -9., 9.);
      histo->SetDirectory(nullptr);
      histo->Sumw2();  // so that Scale() also scales the errors correctly
    }
    for (const auto &hit : planeHits)
      histo->Fill(hit.point().y(), hit.point().x());

    if (!geometry)
      continue;

    // Same transformation the pixel track finder applies: sensor frame -> global frame,
    // using the real geometry (DB geometry + alignment corrections from the global tag).
    auto &histoGlobal = h2HitmapGlobal_[planeId];
    if (!histoGlobal) {
      const TString name = Form("h2HitmapGlobal_arm%u_st%u_rp%u_pl%u",
                                planeId.arm(), planeId.station(), planeId.rp(), planeId.plane());
      histoGlobal = std::make_unique<TH2D>(name, name + ";x [mm];y [mm]; #Phi [p/cm^{2}]", 
        200, 0., 30. * TMath::Cos(18.4 / 180. * TMath::Pi()), 
        240, -16., 8.);
      histoGlobal->SetDirectory(nullptr);
      histoGlobal->Sumw2();
    }
    for (const auto &hit : planeHits) {
      const auto global = geometry->localToGlobal(planeId, CTPPSGeometry::Vector(hit.point().x(), hit.point().y(), 0.));
      histoGlobal->Fill(global.x(), global.y());
    }
  }

  if (!printTracks_)
    return;

  for (const auto &rpTracks : iEvent.get(pixelTrackToken_)) {
    const CTPPSDetId id(rpTracks.detId());
    for (const auto &track : rpTracks)
      if (track.isValid())
        edm::LogPrint("MarioAnalyzer") << "arm " << id.arm() << " station " << id.station() << " rp " << id.rp()
                                       << " pixel track z: " << track.z0();
  }
  for (const auto &rpTracks : iEvent.get(stripTrackToken_)) {
    const CTPPSDetId id(rpTracks.detId());
    for (const auto &track : rpTracks)
      if (track.isValid())
        edm::LogPrint("MarioAnalyzer") << "arm " << id.arm() << " station " << id.station() << " rp " << id.rp()
                                       << " strip track z: " << track.z0();
  }
}

void MarioAnalyzer::endJob() {
  TFile out(outputFileName_.c_str(), "RECREATE");
  if (out.IsZombie())
    throw cms::Exception("FileOpenError") << "Cannot open " << outputFileName_;

  // Luminosity scaling: events and hits are scaled by the same factor, so
  // normalising a hitmap to h1Events is unaffected.
  h1Events_->Scale(scaleFactor_*hit_weight_);
  h1Events_->Write();
  TParameter<double>("scaleFactor", scaleFactor_*hit_weight_).Write();
  for (const auto &[planeId, histo] : h2Hitmap_) {
    const std::string dir = Form("Arm%u_st%u_rp%u", planeId.arm(), planeId.station(), planeId.rp());
    if (!out.Get(dir.c_str()))
      out.mkdir(dir.c_str());
    out.cd(dir.c_str());
    histo->Scale(scaleFactor_*hit_weight_);
    histo->Write();
  }
  for (const auto &[planeId, histo] : h2HitmapGlobal_) {
    out.cd(Form("Arm%u_st%u_rp%u", planeId.arm(), planeId.station(), planeId.rp()));
    histo->Scale(scaleFactor_*hit_weight_);
    histo->Write();
  }
  out.Close();
}

void MarioAnalyzer::fillDescriptions(edm::ConfigurationDescriptions &descriptions) {
  edm::ParameterSetDescription desc;
  desc.add<edm::InputTag>("pixelRecHits", edm::InputTag("ctppsPixelRecHits"));
  desc.add<edm::InputTag>("pixelTracks", edm::InputTag("ctppsPixelLocalTracks"));
  desc.add<edm::InputTag>("stripTracks", edm::InputTag("totemRPLocalTrackFitter"));
  desc.addUntracked<std::string>("outputFileName", "Hitmaps.root");
  desc.addUntracked<bool>("printTracks", false);
  desc.addUntracked<double>("scaleFactor", 1.0);
  desc.addUntracked<bool>("useGeometry", true);
  descriptions.addWithDefaultLabel(desc);
}

DEFINE_FWK_MODULE(MarioAnalyzer);