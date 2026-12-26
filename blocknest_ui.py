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

# 5. bahasa bawaan Inggris (tetap bisa diganti di pengaturan)
def language(s):
    old = 'enumSetting("launcherLanguage", AppLanguage.FOLLOW_SYSTEM)'
    assert old in s
    return s.replace(old, 'enumSetting("launcherLanguage", AppLanguage.ENGLISH)')

edit('setting/LauncherSettings.kt', language)

def apply_at_start(s):
    k = '    LaunchedEffect(Unit) {\n'
    assert k in s
    return s.replace(k, k + '        com.movtery.zalithlauncher.setting.enums.applyLanguage(LauncherSettings.launcherLanguage.getValue())\n', 1)

edit('ui/screens/content/LauncherScreen.kt', apply_at_start)

# 6. teks tambahan BlockNest ke bahasa Inggris
texts = {
    'ui/screens/main/MainScreen.kt': [('"Latar"', '"Background"')],
    'ui/screens/EmptyLoadingScreen.kt': [('"Menyiapkan game…"', '"Preparing game…"')],
    'ui/screens/content/LauncherScreen.kt': [('"Luncurkan"', '"Launch"')],
    'ui/screens/main/BlockNestServerList.kt': [
        ('Cari server…', 'Search servers…'), ('Text("Cari")', 'Text("Search")'),
        ('"Pemain online" else "Populer"', '"Players online" else "Popular"'),
        ('Gagal memuat: $it. Tekan Cari untuk mencoba lagi.', 'Failed to load: $it. Tap Search to retry.'),
        ('"Koneksi gagal"', '"Connection failed"'), ('IP disalin:', 'IP copied:'),
        ('"Salin IP"', '"Copy IP"'), ('"Sebelumnya"', '"Previous"'), ('"Berikutnya"', '"Next"'),
    ],
}
for path, pairs in texts.items():
    def translate(s, pairs=pairs):
        for old, new in pairs:
            assert old in s, old
            s = s.replace(old, new)
        return s
    edit(path, translate)

# 7. akun menggantikan tulisan "BlockNest" di bilah atas
def title(s):
    a = s.index('                if (parent == null) {\n                    if (festivals.isEmpty()) {')
    b = s.index('                } else {\n                    val titleText', a)
    s = s[:a] + '                if (parent == null) {\n                    BlockNestAccountChip(onAccountClick)\n' + s[b:]
    k = '    changeExpandedState: () -> Unit,\n) {'
    assert k in s
    s = s.replace(k, '    changeExpandedState: () -> Unit,\n    onAccountClick: () -> Unit,\n) {', 1)
    k = '                mainScreenKey = mainScreenKey,\n                inLauncherScreen = inLauncherScreen,\n'
    assert k in s
    s = s.replace(k, k + """                onAccountClick = {
                    showServers = false
                    screenBackStackModel.mainScreen.navigateTo(
                        screenKey = NestedNavKey.AccountManager(com.movtery.zalithlauncher.ui.screens.content.FirstLoginMenu.NONE),
                        useClassEquality = true
                    )
                },
""", 1)
    return s + """
@Composable
private fun BlockNestAccountChip(onClick: () -> Unit) {
    val current by com.movtery.zalithlauncher.game.account.AccountsManager.currentAccountFlow.collectAsStateWithLifecycle()
    val account = current
    Row(
        modifier = Modifier
            .guideNode(
                key = com.movtery.zalithlauncher.ui.guide.GuideKeys.Main.Step.Account,
                holeShape = MaterialTheme.shapes.extraLarge,
                preferSide = com.movtery.guide.GuideSide.Below
            )
            .clip(MaterialTheme.shapes.extraLarge)
            .clickable(onClick = onClick)
            .padding(horizontal = 10.dp, vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        if (account != null) {
            com.movtery.zalithlauncher.ui.screens.content.elements.PlayerFace(account = account, avatarSize = 28.dp)
        }
        Text(text = account?.username ?: "Add account", style = MaterialTheme.typography.titleSmall, maxLines = 1)
    }
}
"""

def title_imports(s):
    s = title(s)
    for name in ('androidx.lifecycle.compose.collectAsStateWithLifecycle', 'com.movtery.guide.guideNode'):
        if 'import %s\n' % name not in s:
            s = s.replace('\nimport ', '\nimport %s\nimport ' % name, 1)
    return s

edit('ui/screens/main/MainScreen.kt', title_imports)

# 8. sudut kartu versi dibuat bulat
def corners(s):
    for pos, shape in (('BottomStart', 'topStart = 28.dp, topEnd = 4.dp, bottomEnd = 4.dp, bottomStart = 28.dp'),
                       ('BottomEnd', 'topStart = 4.dp, topEnd = 28.dp, bottomEnd = 28.dp, bottomStart = 4.dp')):
        old = 'rememberSettingsCardShape(CardPosition.%s)' % pos
        assert old in s
        s = s.replace(old, 'androidx.compose.foundation.shape.RoundedCornerShape(%s)' % shape)
    s, n = re.subn(r'val bottomShape = [^\n]+', 'val bottomShape = MaterialTheme.shapes.extraLarge', s)
    assert n == 1, n
    return s

edit('ui/screens/content/LauncherScreen.kt', corners)

# 9. kotak pencarian server lebih ringkas
def search(s):
    s, n = re.subn(r'Modifier\.weight\(1f\),(\n *singleLine)', r'Modifier.weight(1f).height(52.dp),\1', s)
    assert n == 1, n
    for old, new in (('Spacer(Modifier.height(8.dp))', 'Spacer(Modifier.height(4.dp))'),
                     ('padding(10.dp)', 'padding(horizontal = 10.dp, vertical = 6.dp)')):
        assert old in s, old
        s = s.replace(old, new)
    return s

edit('ui/screens/main/BlockNestServerList.kt', search)

# 10. tombol About mengarah ke BlockNest, matikan cek update milik Zalith
def about(s):
    for old, new in (('onClick = checkUpdate\n', 'onClick = { openLink("https://github.com/irham-eng/BlockNest/releases/latest") }\n'),
                     ('openLink(URL_PROJECT) }', 'openLink("https://github.com/irham-eng/BlockNest") }')):
        assert old in s, old
        s = s.replace(old, new)
    return s

edit('ui/screens/content/settings/AboutInfoScreen.kt', about)

def no_auto_update(s):
    old = 'launcherUpgradeViewModel.checkOnAppStart()'
    assert old in s
    return s.replace(old, 'Unit')

edit('ui/activities/MainActivity.kt', no_auto_update)
