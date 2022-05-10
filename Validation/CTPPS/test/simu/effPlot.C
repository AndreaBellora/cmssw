#include "DataFormats/Common/interface/DetSetVector.h"
#include "DataFormats/FWLite/interface/ChainEvent.h"
#include "DataFormats/FWLite/interface/Handle.h"
#include "DataFormats/Provenance/interface/LuminosityBlockRange.h"

#include "DataFormats/CTPPSDetId/interface/CTPPSPixelDetId.h"
#include "DataFormats/CTPPSDetId/interface/TotemRPDetId.h"
#include "DataFormats/CTPPSReco/interface/CTPPSPixelRecHit.h"
#include "DataFormats/CTPPSReco/interface/TotemRPRecHit.h"

#include "DataFormats/ProtonReco/interface/ForwardProton.h"
#include "DataFormats/ProtonReco/interface/ForwardProtonFwd.h"

#include "PPSTrackingEfficiency.h"

#include "TH1D.h"
#include "TMath.h"

void mergePlotsVsXi(TString histName, map<string, map<int, TH1D *>> toMerge,
                    map<string, double> lumi_weights, TFile *out);
void makeEffPlots(bool shiftUp, bool shiftDown);

void effPlot() {
  using namespace std;
  cout << "Running with no shift" << endl;
  makeEffPlots(false, false);
  cout << "Running with shift up" << endl;
  makeEffPlots(true, false);
  cout << "Running with shift down" << endl;
  makeEffPlots(false, true);
}

void makeEffPlots(bool shiftUp = false, bool shiftDown = false) {

  using namespace std;

  if (shiftUp && shiftDown) {
    cout << "Can't shift up and down at the same time" << endl;
    return;
  }

  TFile *validator_file =
      new TFile("/afs/cern.ch/work/a/abellora/Work/CT-PPS/POGPaper/"
                "CMSSW_11_3_X_2021-04-06-1100/src/Validation/CTPPS/test/simu/"
                "validator_simu_2016_preTS2_protons.root");

  fwlite::Handle<reco::ForwardProtonCollection> protons;

  shared_ptr<fwlite::ChainEvent> protons_2016_preTS2 =
      make_shared<fwlite::ChainEvent>(
          vector<string>({"simu_2016_preTS2_protons.root"}));
  // shared_ptr<fwlite::ChainEvent> protons_2016_postTS2 =
  //     make_shared<fwlite::ChainEvent>(
  //         vector<string>({"simu_2016_postTS2_protons.root"}));
  shared_ptr<fwlite::ChainEvent> protons_2017_preTS2 =
      make_shared<fwlite::ChainEvent>(
          vector<string>({"simu_2017_preTS2_protons.root"}));
  shared_ptr<fwlite::ChainEvent> protons_2017_postTS2 =
      make_shared<fwlite::ChainEvent>(
          vector<string>({"simu_2017_postTS2_protons.root"}));
  shared_ptr<fwlite::ChainEvent> protons_2018_preTS1 =
      make_shared<fwlite::ChainEvent>(
          vector<string>({"simu_2018_preTS1_protons.root"}));
  shared_ptr<fwlite::ChainEvent> protons_2018_TS1TS2 =
      make_shared<fwlite::ChainEvent>(
          vector<string>({"simu_2018_TS1TS2_protons.root"}));
  shared_ptr<fwlite::ChainEvent> protons_2018_postTS2 =
      make_shared<fwlite::ChainEvent>(
          vector<string>({"simu_2018_postTS2_protons.root"}));

  map<string, double> lumi_weights = {
      {"2016B", 4291753570.355125427},   {"2016C", 1490748474.430695534},
      {"2016G", 3629501694.956498623},   {"2017B", 2367138592.987761497},
      {"2017C1", 5372685500.084013939},  {"2017C2", 3307991145.520657539},
      {"2017D", 4142765586.060470104},   {"2017E", 9062549689.996923447},
      {"2017F1", 1714884890.072064877},  {"2017F2", 7889974131.627684593},
      {"2017F3", 3642413583.456357479},  {"2018A", 11663794301.404205322},
      {"2018B1", 6135903882.410737991},  {"2018B2", 381720367.201503396},
      {"2018C", 6258246518.342632294},   {"2018D1", 19998142938.951736450},
      {"2018D2", 10498707247.331964493},
  };

  // Eff syst. uncertainty sqrt(far^2 + near^2)
  // double eff2016_systUnc = 2 * TMath::Sqrt(2.) / 100; // sqrt(2%^2+2%^2)
  double eff2016_systUnc = 10. / 100.; // sqrt(2%^2+2%^2)
  double eff2017_systUnc =
      TMath::Sqrt(1 + (1 + 1) * (1 + 1)) / 100; // sqrt(1%^2+(1+1)%^2)
  double eff2017_systUnc_3Plus3 =
      TMath::Sqrt(1 + (1 + 1 + 2) * (1 + 1 + 2)) / 100; // sqrt(1%^2+(1+1+2)%^2)
  double eff2018_systUnc = TMath::Sqrt(2.) / 100;       // sqrt(1%^2+1%^2)
  vector<double> eff_systUnc;

  map<string, map<int, TH1D *>> norm_hists, reco_fraction, eff_hists, t_hists;
  map<string, map<int, TH2D *>> proton_distributions_near;

  shared_ptr<fwlite::ChainEvent> events;
  TString shiftString;
  if (shiftUp)
    shiftString = "_Up";
  else if (shiftDown)
    shiftString = "_Down";
  TString outputFileName = "output" + shiftString + ".root";
  TFile *out = new TFile(outputFileName, "RECREATE");

  for (auto &era : lumi_weights) {
    if (era.first == "2016B" || era.first == "2016C" || era.first == "2016G") {
      events = protons_2016_preTS2;
      eff_systUnc = {eff2016_systUnc, eff2016_systUnc};
    }
    if (era.first == "2017B" || era.first == "2017C1" ||
        era.first == "2017C2" || era.first == "2017D") {
      events = protons_2017_preTS2;
      if (era.first == "2017C2")
        eff_systUnc = {eff2017_systUnc_3Plus3, eff2017_systUnc};
      else
        eff_systUnc = {eff2017_systUnc, eff2017_systUnc};
    }
    if (era.first == "2017E" || era.first == "2017F1" ||
        era.first == "2017F2" || era.first == "2017F3") {
      events = protons_2017_postTS2;
      if (era.first == "2017F3")
        eff_systUnc = {eff2017_systUnc_3Plus3, eff2017_systUnc_3Plus3};
      else if (era.first == "2017F2")
        eff_systUnc = {eff2017_systUnc_3Plus3, eff2017_systUnc};
      else
        eff_systUnc = {eff2017_systUnc, eff2016_systUnc};
    }
    if (era.first == "2018A" || era.first == "2018B1") {
      events = protons_2018_preTS1;
      eff_systUnc = {eff2018_systUnc, eff2018_systUnc};
    }
    if (era.first == "2018B2" || era.first == "2018C" ||
        era.first == "2018D1") {
      events = protons_2018_TS1TS2;
      eff_systUnc = {eff2018_systUnc, eff2018_systUnc};
    }
    if (era.first == "2018D2") {
      events = protons_2018_postTS2;
      eff_systUnc = {eff2018_systUnc, eff2018_systUnc};
    }

    for (int arm = 0; arm < 2; arm++) {
      t_hists[era.first][arm] = new TH1D(
          TString("t_") + TString(to_string(arm)) + "_" + TString(era.first),
          TString("t_") + TString(to_string(arm)) + "_" + TString(era.first),
          100, -10, 10);

      TString sector = (arm == 0) ? "45" : "56";
      norm_hists[era.first][arm] = new TH1D(
          *((TH1D *)validator_file->Get("xi_simu/h_xi_simu_" + sector)));
      norm_hists[era.first][arm]->SetNameTitle(
          TString("NormHist_") + TString(to_string(arm)) + "_" +
              TString(era.first),
          TString("NormHist_") + TString(to_string(arm)) + "_" +
              TString(era.first));
      reco_fraction[era.first][arm] =
          new TH1D(TString("RecoFraction_") + TString(to_string(arm)) + "_" +
                       TString(era.first),
                   TString("RecoFraction_") + TString(to_string(arm)) + "_" +
                       TString(era.first),
                   100, 0, 0.2);
      eff_hists[era.first][arm] =
          new TH1D(TString("Efficiency_") + TString(to_string(arm)) + "_" +
                       TString(era.first),
                   TString("Efficiency_") + TString(to_string(arm)) + "_" +
                       TString(era.first),
                   100, 0, 0.2);
      proton_distributions_near[era.first][arm] =
          new TH2D(TString("ProtonDistribution_") + TString(to_string(arm)) +
                       "_" + TString(era.first),
                   TString("ProtonDistribution_") + TString(to_string(arm)) +
                       "_" + TString(era.first),
                   100, 0. * TMath::Cos(18.4 / 180. * TMath::Pi()),
                   30. * TMath::Cos(18.4 / 180. * TMath::Pi()), 120, -16., 8);
    }

    cout << "Running era " << stoi(era.first.substr(0, 4)) << " "
         << era.first.substr(4, 2) << endl;
    PPSTrackingEfficiency effProducer(era.first.substr(0, 4),
                                      era.first.substr(4, 2));

    // Fill the efficiency vs. xi

    for (events->toBegin(); !events->atEnd(); ++(*events)) {
      protons.getByLabel(*events, "ctppsProtons", "multiRP");

      for (auto &proton : *protons) {
        int arm =
            (proton.lhcSector() == reco::ForwardProton::LHCSector::sector45)
                ? 0
                : 1;
        double shift = 0;
        if (shiftUp)
          shift = eff_systUnc[arm];
        else if (shiftDown)
          shift = -eff_systUnc[arm];
        t_hists[era.first][arm]->Fill(proton.t());
        reco_fraction[era.first][arm]->Fill(proton.xi());
        eff_hists[era.first][arm]->Fill(
            proton.xi(), effProducer.getEfficiency(proton) + shift);
        proton_distributions_near[era.first][arm]->Fill(
            (proton.contributingLocalTracks()[0])->x(),
            (proton.contributingLocalTracks()[0])->y());
      }
    }
    out->cd();

    for (int arm = 0; arm < 2; arm++) {
      t_hists[era.first][arm]->Write();
      norm_hists[era.first][arm]->Write();
      proton_distributions_near[era.first][arm]->Write();
      reco_fraction[era.first][arm]->Divide(
          reco_fraction[era.first][arm], norm_hists[era.first][arm], 1, 1, "B");
      reco_fraction[era.first][arm]->Write();
      eff_hists[era.first][arm]->Divide(eff_hists[era.first][arm],
                                        norm_hists[era.first][arm], 1, 1, "B");
      eff_hists[era.first][arm]->Write();
    }
  }
  mergePlotsVsXi("Efficiency", eff_hists, lumi_weights, out);
  mergePlotsVsXi("Acceptance", reco_fraction, lumi_weights, out);
  out->Close();
}

void mergePlotsVsXi(TString histName, map<string, map<int, TH1D *>> toMerge,
                    map<string, double> lumi_weights, TFile *out) {
  double lumi2016 =
      lumi_weights["2016B"] + lumi_weights["2016C"] + lumi_weights["2016G"];
  double lumi2017 = lumi_weights["2017B"] + lumi_weights["2017C1"] +
                    lumi_weights["2017C2"] + lumi_weights["2017D"] +
                    lumi_weights["2017E"] + lumi_weights["2017F1"] +
                    lumi_weights["2017F2"] + lumi_weights["2017F3"];
  double lumi2018 = lumi_weights["2018A"] + lumi_weights["2018B1"] +
                    lumi_weights["2018B2"] + lumi_weights["2018C"] +
                    lumi_weights["2018D1"] + lumi_weights["2018D2"];
  out->cd();
  for (int arm = 0; arm < 2; arm++) {
    // Compute average efficiencies
    // 2016 weighted average
    TH1D *eff_avg2016 =
        new TH1D(histName + TString("2016_") + TString(to_string(arm)),
                 TString("2016") + TString(";#xi"), 100, 0, 0.2);
    for (auto &era : lumi_weights) {
      if (era.first.substr(0, 4) == "2016") {
        eff_avg2016->Add(toMerge[era.first][arm], era.second / lumi2016);
      }
    }
    eff_avg2016->SetLineWidth(2);
    eff_avg2016->SetLineColor(kGreen + 2);
    eff_avg2016->SetFillStyle(3003);
    eff_avg2016->SetFillColor(kGreen);
    eff_avg2016->Write();

    // 2017 weighted average
    TH1D *eff_avg2017 =
        new TH1D(histName + TString("2017_") + TString(to_string(arm)),
                 TString("2017") + TString(";#xi"), 100, 0, 0.2);
    for (auto &era : lumi_weights) {
      if (era.first.substr(0, 4) == "2017") {
        eff_avg2017->Add(toMerge[era.first][arm], era.second / lumi2017);
      }
    }
    eff_avg2017->SetLineWidth(2);
    eff_avg2017->SetLineColor(kBlue + 2);
    eff_avg2017->SetFillStyle(3003);
    eff_avg2017->SetFillColor(kBlue);
    eff_avg2017->Write();

    // 2017 weighted average
    TH1D *eff_avg2018 =
        new TH1D(histName + TString("2018_") + TString(to_string(arm)),
                 TString("2018") + TString(";#xi"), 100, 0, 0.2);
    for (auto &era : lumi_weights) {
      if (era.first.substr(0, 4) == "2018") {
        eff_avg2018->Add(toMerge[era.first][arm], era.second / lumi2018);
      }
    }
    eff_avg2018->SetLineWidth(2);
    eff_avg2018->SetLineColor(46);
    eff_avg2018->SetLineColor(kRed + 2);
    eff_avg2018->SetFillStyle(3003);
    eff_avg2018->SetFillColor(kRed);
    eff_avg2018->Write();
  }
}