# Tampilan BlockNest: akun di kiri atas, tombol Luncurkan, UI transparan
import re
J = 'ZalithLauncher/src/main/java/com/movtery/zalithlauncher/'

def edit(path, fn):
    s = open(J + path, encoding='utf-8').read()
    s = fn(s)
    open(J + path, 'w', encoding='utf-8').write(s)

def screen(s):
    # 1. buang kartu akun dari panel kanan
    a = s.index('            BackgroundCard(\n                modifier = Modifier\n                    .fillMaxWidth()\n                    .guideNode(\n                        key = GuideKeys.Main.Step.Account,')
    b = s.index('            val isRefreshing by', a)
    s = s[:a] + s[b:]
    # 2. pasang di kiri atas
    k = '            CompositionLocalProvider(LocalActionMenuDrag provides dragState) {'
    assert k in s
    card = '''            BackgroundCard(
                modifier = Modifier
                    .align(if (dockedSide == ActionMenuSide.START) Alignment.TopEnd else Alignment.TopStart)
                    .padding(12.dp)
                    .width(240.dp)
                    .guideNode(
                        key = GuideKeys.Main.Step.Account,
                        holeShape = MaterialTheme.shapes.extraLarge,
                        preferSide = GuideSide.Below
                    ),
                shape = MaterialTheme.shapes.extraLarge,
                onClick = toAccountManageScreen,
            ) {
                AccountAvatarRow(
                    modifier = Modifier.fillMaxWidth(),
                    avatarSize = 38.dp,
                    placeholderSize = 34.dp,
                    textSpacer = 0.dp,
                )
            }

'''
    s = s.replace(k, card + k, 1)
    k = '                            .weight(ContentWeight)\n'
    assert k in s
    s = s.replace(k, k + '                            .padding(top = 72.dp)\n', 1)
    # 3. tombol Luncurkan
    a = s.index('            ScalingIconButton(\n                modifier = Modifier.padding(end = 8.dp),')
    b = s.index('\n        }\n    }\n}\n', a)
    s = s[:a] + '''            androidx.compose.material3.Button(
                modifier = Modifier.padding(end = 8.dp),
                onClick = { onLaunchGame(null) }
            ) {
                Text(text = "Luncurkan", maxLines = 1)
            }''' + s[b:]
    if 'import androidx.compose.foundation.layout.width\n' not in s:
        s = s.replace('\nimport ', '\nimport androidx.compose.foundation.layout.width\nimport ', 1)
    return s

edit('ui/screens/content/LauncherScreen.kt', screen)

# 4. lebih transparan
def settings(s):
    old = 'intSetting("launcherBackgroundOpacity", 80,'
    assert old in s
    return s.replace(old, 'intSetting("launcherBackgroundOpacity", 55,')

edit('setting/LauncherSettings.kt', settings)
