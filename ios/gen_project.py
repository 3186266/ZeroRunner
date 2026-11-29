#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 ZeroRunner.xcodeproj/project.pbxproj。
手写 pbxproj 易错, 用脚本按固定 UUID 生成, 保证结构合法、Xcode 可直接打开。
产物: ZeroRunner.xcodeproj (iOS app, SwiftUI, iOS 16+, 无需签名即可用模拟器运行;
要装真机/出 ipa 再配签名)。
"""
import os, uuid, textwrap

PROJ = "ZeroRunner.xcodeproj"
GROUP = "ZeroRunner"
BUNDLE_ID = "com.zerorun.app"
DEPLOY = "16.0"

# 固定 UUID, 保证可重复生成
def U(seed):
    return uuid.uuid5(uuid.NAMESPACE_DNS, seed).hex[:24].upper()

ROOT = U("root")
MAIN_GRP = U("main_grp")
PRODUCT = U("product")
APP_TGT = U("app_target")
SOURCES_PHASE = U("sources")
FRAMEWORKS_PHASE = U("frameworks")
RESOURCES_PHASE = U("resources")
CONFIG_LIST = U("config_list")
DBG_CFG = U("cfg_dbg")
REL_CFG = U("cfg_rel")
PROJ_CFG_LIST = U("proj_cfg_list")
PROJ_DBG = U("proj_dbg")
PROJ_REL = U("proj_rel")
INFO_PLIST = U("info_plist")

# 源文件清单 (相对 GROUP 目录)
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

def build():
    file_refs = {}      # name -> ref uuid
    build_files = []    # PBXBuildFile entries
    file_ref_lines = []
    group_children = []
    for i, f in enumerate(FILES):
        ref = U("file_" + f)
        bf = U("bf_" + f)
        file_refs[f] = ref
        group_children.append(ref)
        build_files.append(f"\t\t{bf} /* {f} in Sources */ = {{isa = PBXBuildFile; fileRef = {ref} /* {f} */; }};")
        file_ref_lines.append(f"\t\t{ref} /* {f} */ = {{isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = \"{f}\"; sourceTree = \"<group>\"; }};")

    src_build = "\n".join(f"\t\t\t{file_refs[f]} /* {f} in Sources */," for f in FILES)

    pbx = textwrap.dedent(f"""\
    // !$*UTF8*$!
    {{
        archiveVersion = 1;
        classes = {{}};
        objectVersion = 56;
        objects = {{

        /* Begin PBXBuildFile section */
    {chr(10).join(build_files)}
        /* End PBXBuildFile section */

        /* Begin PBXFileReference section */
        {PRODUCT} /* ZeroRunner.app */ = {{isa = PBXFileReference; explicitFileType = wrapper.application; includeInIndex = 0; path = ZeroRunner.app; sourceTree = BUILT_PRODUCTS_DIR; }};
    {chr(10).join(file_ref_lines)}
        /* End PBXFileReference section */

        /* Begin PBXFrameworksBuildPhase section */
        {FRAMEWORKS_PHASE} /* Frameworks */ = {{
            isa = PBXFrameworksBuildPhase;
            buildActionMask = 2147483647;
            files = ();
            runOnlyForDeploymentPostprocessing = 0;
        }};
        /* End PBXFrameworksBuildPhase section */

        /* Begin PBXGroup section */
        {MAIN_GRP} = {{
            isa = PBXGroup;
            children = (
                {INFO_PLIST} /* Info.plist */,
    {chr(10).join('\t\t\t' + c + ' /* file */,' for c in group_children)}
                {PRODUCT} /* Products */,
            );
            sourceTree = "<group>";
        }};
        {ROOT} /* Products */ = {{
            isa = PBXGroup;
            children = (
                {PRODUCT} /* ZeroRunner.app */,
            );
            name = Products;
            sourceTree = "<group>";
        }};
        /* End PBXGroup section */

        /* Begin PBXNativeTarget section */
        {APP_TGT} /* ZeroRunner */ = {{
            isa = PBXNativeTarget;
            buildConfigurationList = {CONFIG_LIST} /* Build configuration list for PBXNativeTarget "ZeroRunner" */;
            buildPhases = (
                {SOURCES_PHASE} /* Sources */,
                {FRAMEWORKS_PHASE} /* Frameworks */,
                {RESOURCES_PHASE} /* Resources */,
            );
            buildRules = ();
            dependencies = ();
            name = ZeroRunner;
            productName = ZeroRunner;
            productReference = {PRODUCT} /* ZeroRunner.app */;
            productType = "com.apple.product-type.application";
        }};
        /* End PBXNativeTarget section */

        /* Begin PBXProject section */
        {ROOT} /* Project object */ = {{
            isa = PBXProject;
            attributes = {{
                BuildIndependentTargetsInParallel = 1;
                LastSwiftUpdateCheck = 1500;
                LastUpgradeCheck = 1500;
                TargetAttributes = {{
                    {APP_TGT} = {{
                        CreatedOnToolsVersion = 15.0;
                    }};
                }};
            }};
            buildConfigurationList = {PROJ_CFG_LIST} /* Build configuration list for PBXProject "ZeroRunner" */;
            compatibilityVersion = "Xcode 14.0";
            developmentRegion = en;
            hasScannedForEncodings = 0;
            knownRegions = ( en, Base, );
            mainGroup = {MAIN_GRP};
            productRefGroup = {ROOT} /* Products */;
            projectDirPath = "";
            projectRoot = "";
            targets = (
                {APP_TGT} /* ZeroRunner */,
            );
        }};
        /* End PBXProject section */

        /* Begin PBXResourcesBuildPhase section */
        {RESOURCES_PHASE} /* Resources */ = {{
            isa = PBXResourcesBuildPhase;
            buildActionMask = 2147483647;
            files = ();
            runOnlyForDeploymentPostprocessing = 0;
        }};
        /* End PBXResourcesBuildPhase section */

        /* Begin PBXSourcesBuildPhase section */
        {SOURCES_PHASE} /* Sources */ = {{
            isa = PBXSourcesBuildPhase;
            buildActionMask = 2147483647;
            files = (
    {src_build}
            );
            runOnlyForDeploymentPostprocessing = 0;
        }};
        /* End PBXSourcesBuildPhase section */

        /* Begin XCBuildConfiguration section */
        {DBG_CFG} /* Debug */ = {{
            isa = XCBuildConfiguration;
            buildSettings = {{
                ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;
                CODE_SIGN_STYLE = Automatic;
                CURRENT_PROJECT_VERSION = 1;
                INFOPLIST_FILE = ZeroRunner/Info.plist;
                INFOPLIST_KEY_UIApplicationSceneManifest_Generation = YES;
                INFOPLIST_KEY_UIApplicationSupportsIndirectInputEvents = YES;
                INFOPLIST_KEY_UISupportedInterfaceOrientations_iPad = "UIInterfaceOrientationPortrait UIInterfaceOrientationPortraitUpsideDown UIInterfaceOrientationLandscapeLeft UIInterfaceOrientationLandscapeRight";
                INFOPLIST_KEY_UISupportedInterfaceOrientations_iPhone = "UIInterfaceOrientationPortrait UIInterfaceOrientationPortraitUpsideDown";
                LD_RUNPATH_SEARCH_PATHS = "$(inherited) @executable_path/Frameworks";
                MARKETING_VERSION = 1.0.0;
                PRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID};
                PRODUCT_NAME = "$(TARGET_NAME)";
                SWIFT_EMIT_LOC_STRINGS = YES;
                SWIFT_VERSION = 5.0;
                TARGETED_DEVICE_FAMILY = "1,2";
                ZRServerURL = "http://192.168.1.10:8787";
            }};
            name = Debug;
        }};
        {REL_CFG} /* Release */ = {{
            isa = XCBuildConfiguration;
            buildSettings = {{
                ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;
                CODE_SIGN_STYLE = Automatic;
                CURRENT_PROJECT_VERSION = 1;
                INFOPLIST_FILE = ZeroRunner/Info.plist;
                INFOPLIST_KEY_UIApplicationSceneManifest_Generation = YES;
                INFOPLIST_KEY_UIApplicationSupportsIndirectInputEvents = YES;
                INFOPLIST_KEY_UISupportedInterfaceOrientations_iPad = "UIInterfaceOrientationPortrait UIInterfaceOrientationPortraitUpsideDown UIInterfaceOrientationLandscapeLeft UIInterfaceOrientationLandscapeRight";
                INFOPLIST_KEY_UISupportedInterfaceOrientations_iPhone = "UIInterfaceOrientationPortrait UIInterfaceOrientationPortraitUpsideDown";
                LD_RUNPATH_SEARCH_PATHS = "$(inherited) @executable_path/Frameworks";
                MARKETING_VERSION = 1.0.0;
                PRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID};
                PRODUCT_NAME = "$(TARGET_NAME)";
                SWIFT_EMIT_LOC_STRINGS = YES;
                SWIFT_VERSION = 5.0;
                TARGETED_DEVICE_FAMILY = "1,2";
                ZRServerURL = "http://192.168.1.10:8787";
            }};
            name = Release;
        }};
        {PROJ_DBG} /* Debug */ = {{
            isa = XCBuildConfiguration;
            buildSettings = {{
                ALWAYS_SEARCH_USER_PATHS = NO;
                CLANG_ENABLE_MODULES = YES;
                CLANG_ENABLE_OBJC_ARC = YES;
                COPY_PHASE_STRIP = NO;
                DEBUG_INFORMATION_FORMAT = dwarf;
                ENABLE_STRICT_OBJC_MSGSEND = YES;
                ENABLE_TESTABILITY = YES;
                ENABLE_USER_SCRIPT_SANDBOXING = YES;
                GCC_C_LANGUAGE_STANDARD = gnu17;
                GCC_DYNAMIC_NO_PIC = NO;
                GCC_OPTIMIZATION_LEVEL = 0;
                GCC_PREPROCESSOR_DEFINITIONS = "DEBUG=1";
                IPHONEOS_DEPLOYMENT_TARGET = {DEPLOY};
                MTLL_ENABLE_DEBUG_INFO = INCLUDE_SOURCE;
                ONLY_ACTIVE_ARCH = YES;
                SDKROOT = iphoneos;
                SWIFT_ACTIVE_COMPILATION_CONDITIONS = "DEBUG";
                SWIFT_OPTIMIZATION_LEVEL = "-Onone";
            }};
            name = Debug;
        }};
        {PROJ_REL} /* Release */ = {{
            isa = XCBuildConfiguration;
            buildSettings = {{
                ALWAYS_SEARCH_USER_PATHS = NO;
                CLANG_ENABLE_MODULES = YES;
                CLANG_ENABLE_OBJC_ARC = YES;
                COPY_PHASE_STRIP = NO;
                DEBUG_INFORMATION_FORMAT = "dwarf-with-dsym";
                ENABLE_NS_ASSERTIONS = NO;
                ENABLE_STRICT_OBJC_MSGSEND = YES;
                GCC_C_LANGUAGE_STANDARD = gnu17;
                IPHONEOS_DEPLOYMENT_TARGET = {DEPLOY};
                MTLL_ENABLE_DEBUG_INFO = NO;
                SDKROOT = iphoneos;
                SWIFT_COMPILATION_MODE = wholemodule;
                SWIFT_OPTIMIZATION_LEVEL = "-O";
                VALIDATE_PRODUCT = YES;
            }};
            name = Release;
        }};
        /* End XCBuildConfiguration section */

        /* Begin XCConfigurationList section */
        {CONFIG_LIST} /* Build configuration list for PBXNativeTarget "ZeroRunner" */ = {{
            isa = XCConfigurationList;
            buildConfigurations = (
                {DBG_CFG} /* Debug */,
                {REL_CFG} /* Release */,
            );
            defaultConfigurationIsVisible = 0;
            defaultConfigurationName = Release;
        }};
        {PROJ_CFG_LIST} /* Build configuration list for PBXProject "ZeroRunner" */ = {{
            isa = XCConfigurationList;
            buildConfigurations = (
                {PROJ_DBG} /* Debug */,
                {PROJ_REL} /* Release */,
            );
            defaultConfigurationIsVisible = 0;
            defaultConfigurationName = Release;
        }};
        /* End XCConfigurationList section */
        }};
        rootObject = {ROOT} /* Project object */;
    }}
    """)
    return pbx

def main():
    os.makedirs(PROJ, exist_ok=True)
    with open(os.path.join(PROJ, "project.pbxproj"), "w", encoding="utf-8") as f:
        f.write(build())
    print("✓ 生成", os.path.join(PROJ, "project.pbxproj"))
    # 把 scheme 里的占位符替换成真实 target uuid
    scheme_src = os.path.join(PROJ, "xcshareddata", "xcschemes", "ZeroRunner.xcscheme")
    if os.path.exists(scheme_src):
        txt = open(scheme_src, encoding="utf-8").read()
        txt = txt.replace("APP_TGT_UUID", APP_TGT)
        open(scheme_src, "w", encoding="utf-8").write(txt)
        print("✓ 补全 scheme target uuid:", APP_TGT)

if __name__ == "__main__":
    main()
