#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 ZeroRunner.xcodeproj (project.pbxproj + shared scheme)。

结构要点(上一版崩溃根因):
  1) PBXSourcesBuildPhase.files 必须引用 PBXBuildFile 的 UUID, 不是 PBXFileReference
  2) PBXProject 与 Products PBXGroup 必须用不同 UUID (上一版都用 ROOT 导致冲突)
  3) group children 里不能引用未定义的 PBXFileReference (上一版 INFO_PLIST 悬空)
  4) 资产目录 Assets.xcassets 必须有 FileReference + 在 Resources phase 挂 PBXBuildFile
  5) scheme 的 BlueprintIdentifier 必须与 PBXNativeTarget UUID 完全一致
所有 UUID 用 uuid5 固定, 可重复生成。
"""
import os
import uuid

PROJ = "ZeroRunner.xcodeproj"
SCHEME_DIR = os.path.join(PROJ, "xcshareddata", "xcschemes")
BUNDLE_ID = "com.zerorun.app"
DEPLOY = "16.0"
SERVER_URL = "http://192.168.1.10:8787"


def U(seed):
    return uuid.uuid5(uuid.NAMESPACE_DNS, "zerorun." + seed).hex[:24].upper()


# ---- 唯一 UUID ----
ROOT = U("project_object")          # PBXProject
MAIN_GROUP = U("main_group")        # PBXGroup (main)
PRODUCTS_GROUP = U("products_group")  # PBXGroup (products)
PRODUCT_REF = U("product_ref")      # PBXFileReference (app)
APP_TARGET = U("app_target")        # PBXNativeTarget
SOURCES_PHASE = U("sources_phase")  # PBXSourcesBuildPhase
FRAMEWORKS_PHASE = U("frameworks_phase")
RESOURCES_PHASE = U("resources_phase")
TARGET_CFG_LIST = U("target_cfg_list")
PROJ_CFG_LIST = U("project_cfg_list")
TARGET_DBG = U("target_dbg")
TARGET_REL = U("target_rel")
PROJ_DBG = U("project_dbg")
PROJ_REL = U("project_rel")
ASSET_REF = U("asset_catalog_ref")       # PBXFileReference (Assets.xcassets)
ASSET_BF = U("asset_catalog_bf")         # PBXBuildFile (Assets.xcassets in Resources)

# ---- 源文件清单 (相对 ZeroRunner/ 目录) ----
FILES = [
    "ZeroRunnerApp.swift",
    "DesignSystem/Theme.swift",
    "Models/Models.swift",
    "Models/AnyCodable.swift",
    "Services/ApiClient.swift",
    "Services/CarStore.swift",
    "Views/RootView.swift",
    "Views/LoginView.swift",
    "Views/HomeView.swift",
    "Views/ControlView.swift",
    "Views/LocationView.swift",
    "Views/TripsView.swift",
    "Views/ProfileView.swift",
]


def build_pbxproj():
    build_file_lines = []
    file_ref_lines = []
    sources_files = []       # 引用 PBXBuildFile UUID
    group_children = []      # 引用 PBXFileReference UUID

    for f in FILES:
        ref = U("fileref_" + f)
        bf = U("buildfile_" + f)
        # xcodeproj 位于 ios/ 目录, 而源码在 ios/ZeroRunner/, 故 path 需带 ZeroRunner/ 前缀
        file_ref_lines.append(
            f'\t\t{ref} /* {f} */ = {{isa = PBXFileReference; '
            f'lastKnownFileType = sourcecode.swift; path = "ZeroRunner/{f}"; sourceTree = "<group>"; }};'
        )
        build_file_lines.append(
            f'\t\t{bf} /* {f} in Sources */ = {{isa = PBXBuildFile; '
            f'fileRef = {ref} /* {f} */; }};'
        )
        sources_files.append(f'\t\t\t{bf} /* {f} in Sources */,')
        group_children.append(f'\t\t\t{ref} /* {f} */,')

    L = []
    A = L.append
    A("// !$*UTF8*$!")
    A("{")
    A("\tarchiveVersion = 1;")
    A("\tclasses = {")
    A("\t};")
    A("\tobjectVersion = 56;")
    A("\tobjects = {")
    A("")
    A("/* Begin PBXBuildFile section */")
    L.extend(build_file_lines)
    A(f'\t\t{ASSET_BF} /* Assets.xcassets in Resources */ = {{isa = PBXBuildFile; fileRef = {ASSET_REF} /* Assets.xcassets */; }};')
    A("/* End PBXBuildFile section */")
    A("")
    A("/* Begin PBXFileReference section */")
    A(f'\t{PRODUCT_REF} /* ZeroRunner.app */ = {{isa = PBXFileReference; explicitFileType = wrapper.application; includeInIndex = 0; path = ZeroRunner.app; sourceTree = BUILT_PRODUCTS_DIR; }};')
    L.extend(file_ref_lines)
    A(f'\t{ASSET_REF} /* Assets.xcassets */ = {{isa = PBXFileReference; lastKnownFileType = folder.assetcatalog; path = "ZeroRunner/Assets.xcassets"; sourceTree = "<group>"; }};')
    A("/* End PBXFileReference section */")
    A("")
    A("/* Begin PBXFrameworksBuildPhase section */")
    A(f"\t{FRAMEWORKS_PHASE} /* Frameworks */ = {{")
    A("\t\tisa = PBXFrameworksBuildPhase;")
    A("\t\tbuildActionMask = 2147483647;")
    A("\t\tfiles = (")
    A("\t\t);")
    A("\t\trunOnlyForDeploymentPostprocessing = 0;")
    A("\t};")
    A("/* End PBXFrameworksBuildPhase section */")
    A("")
    A("/* Begin PBXGroup section */")
    A(f"\t{MAIN_GROUP} = {{")
    A("\t\tisa = PBXGroup;")
    A("\t\tchildren = (")
    L.extend(group_children)
    A(f'\t\t\t{ASSET_REF} /* Assets.xcassets */,')
    A(f'\t\t\t{PRODUCTS_GROUP} /* Products */,')
    A("\t\t);")
    A('\t\tsourceTree = "<group>";')
    A("\t};")
    A(f'\t{PRODUCTS_GROUP} /* Products */ = {{')
    A("\t\tisa = PBXGroup;")
    A("\t\tchildren = (")
    A(f'\t\t\t{PRODUCT_REF} /* ZeroRunner.app */,')
    A("\t\t);")
    A("\t\tname = Products;")
    A('\t\tsourceTree = "<group>";')
    A("\t};")
    A("/* End PBXGroup section */")
    A("")
    A("/* Begin PBXNativeTarget section */")
    A(f"\t{APP_TARGET} /* ZeroRunner */ = {{")
    A("\t\tisa = PBXNativeTarget;")
    A(f"\t\tbuildConfigurationList = {TARGET_CFG_LIST} /* Build configuration list for PBXNativeTarget \"ZeroRunner\" */;")
    A("\t\tbuildPhases = (")
    A(f"\t\t\t{SOURCES_PHASE} /* Sources */,")
    A(f"\t\t\t{FRAMEWORKS_PHASE} /* Frameworks */,")
    A(f"\t\t\t{RESOURCES_PHASE} /* Resources */,")
    A("\t\t);")
    A("\t\tbuildRules = (")
    A("\t\t);")
    A("\t\tdependencies = (")
    A("\t\t);")
    A("\t\tname = ZeroRunner;")
    A("\t\tproductName = ZeroRunner;")
    A(f"\t\tproductReference = {PRODUCT_REF} /* ZeroRunner.app */;")
    A('\t\tproductType = "com.apple.product-type.application";')
    A("\t};")
    A("/* End PBXNativeTarget section */")
    A("")
    A("/* Begin PBXProject section */")
    A(f"\t{ROOT} /* Project object */ = {{")
    A("\t\tisa = PBXProject;")
    A("\t\tattributes = {")
    A("\t\t\tBuildIndependentTargetsInParallel = 1;")
    A("\t\t\tLastSwiftUpdateCheck = 1500;")
    A("\t\t\tLastUpgradeCheck = 1500;")
    A("\t\t\tTargetAttributes = {")
    A(f"\t\t\t\t{APP_TARGET} = {{")
    A("\t\t\t\t\tCreatedOnToolsVersion = 15.0;")
    A("\t\t\t\t};")
    A("\t\t\t};")
    A("\t\t};")
    A(f'\t\tbuildConfigurationList = {PROJ_CFG_LIST} /* Build configuration list for PBXProject "ZeroRunner" */;')
    A('\t\tcompatibilityVersion = "Xcode 14.0";')
    A("\t\tdevelopmentRegion = en;")
    A("\t\thasScannedForEncodings = 0;")
    A("\t\tknownRegions = (")
    A("\t\t\ten,")
    A("\t\t\tBase,")
    A("\t\t);")
    A(f"\t\tmainGroup = {MAIN_GROUP};")
    A(f"\t\tproductRefGroup = {PRODUCTS_GROUP} /* Products */;")
    A('\t\tprojectDirPath = "";')
    A('\t\tprojectRoot = "";')
    A("\t\ttargets = (")
    A(f"\t\t\t{APP_TARGET} /* ZeroRunner */,")
    A("\t\t);")
    A("\t};")
    A("/* End PBXProject section */")
    A("")
    A("/* Begin PBXResourcesBuildPhase section */")
    A(f"\t{RESOURCES_PHASE} /* Resources */ = {{")
    A("\t\tisa = PBXResourcesBuildPhase;")
    A("\t\tbuildActionMask = 2147483647;")
    A("\t\tfiles = (")
    A(f'\t\t\t{ASSET_BF} /* Assets.xcassets in Resources */,')
    A("\t\t);")
    A("\t\trunOnlyForDeploymentPostprocessing = 0;")
    A("\t};")
    A("/* End PBXResourcesBuildPhase section */")
    A("")
    A("/* Begin PBXSourcesBuildPhase section */")
    A(f"\t{SOURCES_PHASE} /* Sources */ = {{")
    A("\t\tisa = PBXSourcesBuildPhase;")
    A("\t\tbuildActionMask = 2147483647;")
    A("\t\tfiles = (")
    L.extend(sources_files)
    A("\t\t);")
    A("\t\trunOnlyForDeploymentPostprocessing = 0;")
    A("\t};")
    A("/* End PBXSourcesBuildPhase section */")
    A("")
    A("/* Begin XCBuildConfiguration section */")

    def target_cfg(name, cfg_uuid):
        A(f"\t{cfg_uuid} /* {name} */ = {{")
        A("\t\tisa = XCBuildConfiguration;")
        A("\t\tbuildSettings = {")
        A("\t\t\tCODE_SIGN_STYLE = Automatic;")
        A("\t\t\tCURRENT_PROJECT_VERSION = 1;")
        A("\t\t\tINFOPLIST_FILE = ZeroRunner/Info.plist;")
        A("\t\t\tLD_RUNPATH_SEARCH_PATHS = \"$(inherited) @executable_path/Frameworks\";")
        A("\t\t\tMARKETING_VERSION = 1.0.0;")
        A(f"\t\t\tPRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID};")
        A('\t\t\tPRODUCT_NAME = "$(TARGET_NAME)";')
        A("\t\t\tSWIFT_EMIT_LOC_STRINGS = YES;")
        A("\t\t\tSWIFT_VERSION = 5.0;")
        A('\t\t\tTARGETED_DEVICE_FAMILY = "1,2";')
        A(f'\t\t\tZRServerURL = "{SERVER_URL}";')
        A("\t\t};")
        A(f"\t\tname = {name};")
        A("\t};")

    target_cfg("Debug", TARGET_DBG)
    target_cfg("Release", TARGET_REL)

    A(f"\t{PROJ_DBG} /* Debug */ = {{")
    A("\t\tisa = XCBuildConfiguration;")
    A("\t\tbuildSettings = {")
    A("\t\t\tALWAYS_SEARCH_USER_PATHS = NO;")
    A("\t\t\tCLANG_ENABLE_MODULES = YES;")
    A("\t\t\tCLANG_ENABLE_OBJC_ARC = YES;")
    A("\t\t\tCOPY_PHASE_STRIP = NO;")
    A("\t\t\tDEBUG_INFORMATION_FORMAT = dwarf;")
    A("\t\t\tENABLE_STRICT_OBJC_MSGSEND = YES;")
    A("\t\t\tENABLE_TESTABILITY = YES;")
    A("\t\t\tGCC_C_LANGUAGE_STANDARD = gnu17;")
    A("\t\t\tGCC_OPTIMIZATION_LEVEL = 0;")
    A("\t\t\tGCC_PREPROCESSOR_DEFINITIONS = \"DEBUG=1\";")
    A(f"\t\t\tIPHONEOS_DEPLOYMENT_TARGET = {DEPLOY};")
    A("\t\t\tONLY_ACTIVE_ARCH = YES;")
    A("\t\t\tSDKROOT = iphoneos;")
    A('\t\t\tSWIFT_ACTIVE_COMPILATION_CONDITIONS = "DEBUG";')
    A('\t\t\tSWIFT_OPTIMIZATION_LEVEL = "-Onone";')
    A("\t\t};")
    A("\t\tname = Debug;")
    A("\t};")

    A(f"\t{PROJ_REL} /* Release */ = {{")
    A("\t\tisa = XCBuildConfiguration;")
    A("\t\tbuildSettings = {")
    A("\t\t\tALWAYS_SEARCH_USER_PATHS = NO;")
    A("\t\t\tCLANG_ENABLE_MODULES = YES;")
    A("\t\t\tCLANG_ENABLE_OBJC_ARC = YES;")
    A("\t\t\tCOPY_PHASE_STRIP = NO;")
    A('\t\t\tDEBUG_INFORMATION_FORMAT = "dwarf-with-dsym";')
    A("\t\t\tENABLE_NS_ASSERTIONS = NO;")
    A("\t\t\tENABLE_STRICT_OBJC_MSGSEND = YES;")
    A("\t\t\tGCC_C_LANGUAGE_STANDARD = gnu17;")
    A(f"\t\t\tIPHONEOS_DEPLOYMENT_TARGET = {DEPLOY};")
    A("\t\t\tSDKROOT = iphoneos;")
    A("\t\t\tSWIFT_COMPILATION_MODE = wholemodule;")
    A('\t\t\tSWIFT_OPTIMIZATION_LEVEL = "-O";')
    A("\t\t\tVALIDATE_PRODUCT = YES;")
    A("\t\t};")
    A("\t\tname = Release;")
    A("\t};")
    A("/* End XCBuildConfiguration section */")
    A("")
    A("/* Begin XCConfigurationList section */")
    A(f'\t{TARGET_CFG_LIST} /* Build configuration list for PBXNativeTarget "ZeroRunner" */ = {{')
    A("\t\tisa = XCConfigurationList;")
    A("\t\tbuildConfigurations = (")
    A(f"\t\t\t{TARGET_DBG} /* Debug */,")
    A(f"\t\t\t{TARGET_REL} /* Release */,")
    A("\t\t);")
    A("\t\tdefaultConfigurationIsVisible = 0;")
    A("\t\tdefaultConfigurationName = Release;")
    A("\t};")
    A(f'\t{PROJ_CFG_LIST} /* Build configuration list for PBXProject "ZeroRunner" */ = {{')
    A("\t\tisa = XCConfigurationList;")
    A("\t\tbuildConfigurations = (")
    A(f"\t\t\t{PROJ_DBG} /* Debug */,")
    A(f"\t\t\t{PROJ_REL} /* Release */,")
    A("\t\t);")
    A("\t\tdefaultConfigurationIsVisible = 0;")
    A("\t\tdefaultConfigurationName = Release;")
    A("\t};")
    A("/* End XCConfigurationList section */")
    A("\t};")
    A(f"\trootObject = {ROOT} /* Project object */;")
    A("}")
    return "\n".join(L) + "\n"


def build_scheme():
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<Scheme
   LastUpgradeVersion = "1500"
   version = "1.3">
   <BuildAction
      parallelizeBuildables = "YES"
      buildImplicitDependencies = "YES">
      <BuildActionEntries>
         <BuildActionEntry
            buildForTesting = "YES"
            buildForRunning = "YES"
            buildForProfiling = "YES"
            buildForArchiving = "YES"
            buildForAnalyzing = "YES">
            <BuildableReference
               BuildableIdentifier = "primary"
               BlueprintIdentifier = "{APP_TARGET}"
               BuildableName = "ZeroRunner.app"
               BlueprintName = "ZeroRunner"
               ReferencedContainer = "container:ZeroRunner.xcodeproj">
            </BuildableReference>
         </BuildActionEntry>
      </BuildActionEntries>
   </BuildAction>
   <TestAction
      buildConfiguration = "Debug"
      selectedDebuggerIdentifier = "Xcode.DebuggerFoundation.Debugger.LLDB"
      selectedLauncherIdentifier = "Xcode.DebuggerFoundation.Launcher.LLDB"
      shouldUseLaunchSchemeArgsEnv = "YES">
   </TestAction>
   <LaunchAction
      buildConfiguration = "Debug"
      selectedDebuggerIdentifier = "Xcode.DebuggerFoundation.Debugger.LLDB"
      selectedLauncherIdentifier = "Xcode.DebuggerFoundation.Launcher.LLDB"
      launchStyle = "0"
      useCustomWorkingDirectory = "NO"
      ignoresPersistentStateOnLaunch = "NO"
      debugDocumentVersioning = "YES"
      allowLocationSimulation = "YES">
   </LaunchAction>
   <ProfileAction
      buildConfiguration = "Release"
      shouldUseLaunchSchemeArgsEnv = "NO"
      savedToolIdentifier = ""
      useCustomWorkingDirectory = "NO">
      <BuildableReference
         BuildableIdentifier = "primary"
         BlueprintIdentifier = "{APP_TARGET}"
         BuildableName = "ZeroRunner.app"
         BlueprintName = "ZeroRunner"
         ReferencedContainer = "container:ZeroRunner.xcodeproj">
      </BuildableReference>
   </ProfileAction>
   <AnalyzeAction
      buildConfiguration = "Debug"
      shouldUseLaunchSchemeArgsEnv = "YES">
   </AnalyzeAction>
   <ArchiveAction
      buildConfiguration = "Release"
      revealArchiveInOrganizer = "YES">
   </ArchiveAction>
</Scheme>
'''


def verify():
    """自检: 所有 files = (...) 里引用的 build file UUID 都有定义, 无悬空引用。"""
    pbx = build_pbxproj()
    import re
    # 定义行: UUID 在同一行后跟着 "= {" (对象定义)
    defined = set(re.findall(r"([0-9A-F]{24})[^\n]*?= \{", pbx))
    # 所有出现的 UUID
    all_ids = set(re.findall(r"\b[0-9A-F]{24}\b", pbx))
    missing = all_ids - defined
    assert not missing, f"悬空引用: {missing}"
    print(f"✓ pbxproj 自检通过: {len(defined)} 个对象定义, 无悬空引用")


def main():
    os.makedirs(PROJ, exist_ok=True)
    os.makedirs(SCHEME_DIR, exist_ok=True)
    verify()
    with open(os.path.join(PROJ, "project.pbxproj"), "w", encoding="utf-8", newline="\n") as f:
        f.write(build_pbxproj())
    print("✓ 生成", os.path.join(PROJ, "project.pbxproj"))
    with open(os.path.join(SCHEME_DIR, "ZeroRunner.xcscheme"), "w", encoding="utf-8", newline="\n") as f:
        f.write(build_scheme())
    print("✓ 生成 scheme, BlueprintIdentifier =", APP_TARGET)


if __name__ == "__main__":
    main()
