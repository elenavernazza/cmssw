import FWCore.ParameterSet.Config as cms

from PhysicsTools.NanoAOD.common_cff import Var
from PhysicsTools.NanoAOD.custom_btv_cff import update_jets_AK4
from PhysicsTools.PatAlgos.tools.helpers import getPatAlgosToolsTask


def addBsTauTauUParT(process):
    process.customizeJetTask = cms.Task()
    process.schedule.associate(process.customizeJetTask)
    process = update_jets_AK4(process)

    process.pfMyUnifiedParticleTransformerAK4TagInfosPuppiWithDeepInfo = (
        process.pfUnifiedParticleTransformerAK4TagInfosPuppiWithDeepInfo.clone()
    )
    process.pfMyUnifiedParticleTransformerAK4JetTagsPuppiWithDeepInfo = cms.EDProducer(
        "BHiveUnifiedParticleTransformerAK4ONNXJetTagsProducer",
        src=cms.InputTag("pfMyUnifiedParticleTransformerAK4TagInfosPuppiWithDeepInfo"),
        input_names=cms.vstring("input_1", "input_2", "input_3", "input_4", "input_5"),
        model_path=cms.FileInPath(
            "RecoBTag/Combined/data/UParTAK4/PUPPI/BsTauTau/part_run3_bstautau_btag_edge_sumref.onnx"
        ),
        output_names=cms.vstring("output"),
        flav_names=cms.vstring("b", "lepb", "c", "uds", "g", "ditauh", "ditaumu", "ditaue"),
    )
    process.pfMyUParTMassRegressionJetTagsPuppiWithDeepInfo = cms.EDProducer(
        "BHiveUParTMassRegressionONNXJetTagsProducer",
        src=cms.InputTag("pfMyUnifiedParticleTransformerAK4TagInfosPuppiWithDeepInfo"),
        input_names=cms.vstring("input_1", "input_2", "input_3"),
        model_path=cms.FileInPath(
            "RecoBTag/Combined/data/UParTAK4/PUPPI/BsTauTau/UParT_v0_mass_reg.onnx"
        ),
        output_names=cms.vstring("classification", "regression"),
        output_labels=cms.vstring(
            "ditauh", "ditaumu", "ditaue", "bkg", "masscentral", "massq16", "massq84", "ptnu"
        ),
    )
    process.pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo = cms.EDProducer(
        "BTagProbabilityToDiscriminator",
        discriminators=cms.VPSet(
            cms.PSet(
                name=cms.string("tauhtauh"),
                numerator=cms.VInputTag(
                    cms.InputTag("pfMyUnifiedParticleTransformerAK4JetTagsPuppiWithDeepInfo", "ditauh")
                ),
                denominator=cms.VInputTag(),
            ),
            cms.PSet(
                name=cms.string("tauhtaue"),
                numerator=cms.VInputTag(
                    cms.InputTag("pfMyUnifiedParticleTransformerAK4JetTagsPuppiWithDeepInfo", "ditaue")
                ),
                denominator=cms.VInputTag(),
            ),
            cms.PSet(
                name=cms.string("tauhtaumu"),
                numerator=cms.VInputTag(
                    cms.InputTag("pfMyUnifiedParticleTransformerAK4JetTagsPuppiWithDeepInfo", "ditaumu")
                ),
                denominator=cms.VInputTag(),
            ),
            cms.PSet(
                name=cms.string("probb"),
                numerator=cms.VInputTag(
                    cms.InputTag("pfMyUnifiedParticleTransformerAK4JetTagsPuppiWithDeepInfo", "b"),
                    cms.InputTag("pfMyUnifiedParticleTransformerAK4JetTagsPuppiWithDeepInfo", "lepb"),
                ),
                denominator=cms.VInputTag(),
            ),
            cms.PSet(
                name=cms.string("probc"),
                numerator=cms.VInputTag(
                    cms.InputTag("pfMyUnifiedParticleTransformerAK4JetTagsPuppiWithDeepInfo", "c")
                ),
                denominator=cms.VInputTag(),
            ),
            cms.PSet(
                name=cms.string("probother"),
                numerator=cms.VInputTag(
                    cms.InputTag("pfMyUnifiedParticleTransformerAK4JetTagsPuppiWithDeepInfo", "uds"),
                    cms.InputTag("pfMyUnifiedParticleTransformerAK4JetTagsPuppiWithDeepInfo", "g"),
                ),
                denominator=cms.VInputTag(),
            ),
        ),
    )

    getPatAlgosToolsTask(process).add(
        process.pfMyUnifiedParticleTransformerAK4TagInfosPuppiWithDeepInfo,
        process.pfMyUnifiedParticleTransformerAK4JetTagsPuppiWithDeepInfo,
        process.pfMyUParTMassRegressionJetTagsPuppiWithDeepInfo,
        process.pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo,
    )

    process.updatedPatJetsTransientCorrectedPuppiWithDeepInfo.tagInfoSources.append(
        cms.InputTag("pfMyUnifiedParticleTransformerAK4TagInfosPuppiWithDeepInfo")
    )
    process.updatedPatJetsTransientCorrectedPuppiWithDeepInfo.discriminatorSources += cms.VInputTag(
        *[
            cms.InputTag("pfMyUnifiedParticleTransformerAK4JetTagsPuppiWithDeepInfo", name)
            for name in process.pfMyUnifiedParticleTransformerAK4JetTagsPuppiWithDeepInfo.flav_names
        ],
        cms.InputTag("pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo", "tauhtauh"),
        cms.InputTag("pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo", "tauhtaumu"),
        cms.InputTag("pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo", "tauhtaue"),
        cms.InputTag("pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo", "probb"),
        cms.InputTag("pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo", "probc"),
        cms.InputTag("pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo", "probother"),
        *[
            cms.InputTag("pfMyUParTMassRegressionJetTagsPuppiWithDeepInfo", name)
            for name in process.pfMyUParTMassRegressionJetTagsPuppiWithDeepInfo.output_labels
        ],
    )

    process.customJetExtTable = cms.EDProducer(
        "SimplePATJetFlatTableProducer",
        src=process.jetPuppiTable.src,
        cut=process.jetPuppiTable.cut,
        name=process.jetPuppiTable.name,
        doc=process.jetPuppiTable.doc,
        singleton=cms.bool(False),
        extension=cms.bool(True),
        variables=cms.PSet(
            btagMyUParTditauh=Var(
                "bDiscriminator('pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo:tauhtauh')",
                float,
                precision=12,
                doc="b-hive UParT hadronic ditau score",
            ),
            btagMyUParTditaumu=Var(
                "bDiscriminator('pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo:tauhtaumu')",
                float,
                precision=12,
                doc="b-hive UParT muonic ditau score",
            ),
            btagMyUParTditaue=Var(
                "bDiscriminator('pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo:tauhtaue')",
                float,
                precision=12,
                doc="b-hive UParT electronic ditau score",
            ),
            btagMyUParTprobb=Var(
                "bDiscriminator('pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo:probb')",
                float,
                precision=12,
                doc="b-hive UParT b score",
            ),
            btagMyUParTprobc=Var(
                "bDiscriminator('pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo:probc')",
                float,
                precision=12,
                doc="b-hive UParT c score",
            ),
            btagMyUParTprobother=Var(
                "bDiscriminator('pfMyUnifiedParticleTransformerAK4DiscriminatorsJetTagsPuppiWithDeepInfo:probother')",
                float,
                precision=12,
                doc="b-hive UParT other score",
            ),
            btagUParTRegBkg=Var(
                "bDiscriminator('pfMyUParTMassRegressionJetTagsPuppiWithDeepInfo:bkg')",
                float,
                precision=10,
                doc="UParT regression-model background probability",
            ),
            btagUParTRegDiTauE=Var(
                "bDiscriminator('pfMyUParTMassRegressionJetTagsPuppiWithDeepInfo:ditaue')",
                float,
                precision=10,
                doc="UParT regression-model electronic ditau probability",
            ),
            btagUParTRegDiTauH=Var(
                "bDiscriminator('pfMyUParTMassRegressionJetTagsPuppiWithDeepInfo:ditauh')",
                float,
                precision=10,
                doc="UParT regression-model hadronic ditau probability",
            ),
            btagUParTRegDiTauMu=Var(
                "bDiscriminator('pfMyUParTMassRegressionJetTagsPuppiWithDeepInfo:ditaumu')",
                float,
                precision=10,
                doc="UParT regression-model muonic ditau probability",
            ),
        ),
    )
    process.customizeJetTask.add(process.customJetExtTable)
    return process
