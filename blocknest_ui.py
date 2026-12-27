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
                    showServers = false; showProfile = true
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

# 11. Profile, Kode Teman, dan favorit server (semua tersimpan di HP)
PKG = 'ui/screens/main/'
# Isi dua nilai ini dari proyek Firebase milikmu
FIREBASE_DB_URL = 'https://blocknest-launcher-default-rtdb.asia-southeast1.firebasedatabase.app'   # contoh: https://nama-proyek-default-rtdb.firebaseio.com
FIREBASE_API_KEY = 'AIzaSyCLFHG02fm_AvUesNcPAsYaX1epSmkQz8Q'  # Web API Key di Project settings

# ikon orang untuk tombol Profile
open('ZalithLauncher/src/main/res/drawable/ic_bn_person.xml', 'w', encoding='utf-8').write(
    '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" '
    'android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFFFF" '
    'android:pathData="M12,12a4,4 0,1 0,0 -8a4,4 0,0 0,0 8zM12,14c-2.7,0 -8,1.3 -8,4v2h16v-2c0,-2.7 -5.3,-4 -8,-4z"/></vector>')

kt = '''package com.movtery.zalithlauncher.ui.screens.main

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.widget.Toast
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.movtery.zalithlauncher.game.account.AccountsManager
import com.movtery.zalithlauncher.game.account.wardrobe.skin.AccountSkinStore
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.util.Base64
import androidx.compose.foundation.Image
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.asImageBitmap
import com.movtery.zalithlauncher.ui.screens.content.BlockNestModel
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.security.SecureRandom

private const val DB = "__DB__"
private const val KEY = "__KEY__"
private val online get() = DB.isNotBlank() && KEY.isNotBlank()

private fun http(method: String, url: String, body: String? = null, type: String = "application/json"): String {
    val c = URL(url).openConnection() as HttpURLConnection
    c.connectTimeout = 15000
    c.readTimeout = 15000
    c.requestMethod = method
    try {
        if (body != null) {
            c.doOutput = true
            c.setRequestProperty("Content-Type", type)
            c.outputStream.use { it.write(body.toByteArray()) }
        }
        if (c.responseCode !in 200..299) error("HTTP " + c.responseCode)
        return c.inputStream.bufferedReader().use { it.readText() }
    } finally {
        c.disconnect()
    }
}

private data class Friend(val first: String, val second: String, val third: String, val skin: String)

// wajah karakter dari file skin: kepala (8,8) ditumpuk lapisan topi (40,8)
private fun faceOf(skin: String): Bitmap? = runCatching {
    val bytes = Base64.decode(skin, Base64.DEFAULT)
    val full = BitmapFactory.decodeByteArray(bytes, 0, bytes.size)!!
    val u = full.width / 64
    val face = Bitmap.createBitmap(8 * u, 8 * u, Bitmap.Config.ARGB_8888)
    val canvas = android.graphics.Canvas(face)
    canvas.drawBitmap(Bitmap.createBitmap(full, 8 * u, 8 * u, 8 * u, 8 * u), 0f, 0f, null)
    canvas.drawBitmap(Bitmap.createBitmap(full, 40 * u, 8 * u, 8 * u, 8 * u), 0f, 0f, null)
    face
}.getOrNull()

private fun newCode(): String {
    val chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    val random = SecureRandom()
    val s = (1..8).map { chars[random.nextInt(chars.length)] }.joinToString("")
    return s.take(4) + "-" + s.drop(4)
}

// login anonim, lalu simpan nama dan IP di bawah kode milik sendiri
private fun publish(context: Context, name: String, ip: String, bio: String, skin: String): String {
    val prefs = context.getSharedPreferences("blocknest", Context.MODE_PRIVATE)
    var refresh = prefs.getString("refresh", null)
    val token: String
    val uid: String
    if (refresh == null) {
        val r = JSONObject(http("POST", "https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=" + KEY, JSONObject().put("returnSecureToken", true).toString()))
        token = r.getString("idToken")
        uid = r.getString("localId")
        refresh = r.getString("refreshToken")
    } else {
        val r = JSONObject(http("POST", "https://securetoken.googleapis.com/v1/token?key=" + KEY, "grant_type=refresh_token&refresh_token=" + refresh, "application/x-www-form-urlencoded"))
        token = r.getString("id_token")
        uid = r.getString("user_id")
        refresh = r.getString("refresh_token")
    }
    prefs.edit().putString("refresh", refresh).apply()
    val code = prefs.getString("code", null) ?: newCode()
    http("PUT", DB.trimEnd('/') + "/u/" + code + ".json?auth=" + token, JSONObject().put("o", uid).put("n", name).put("ip", ip).put("b", bio).put("s", skin).toString())
    prefs.edit().putString("code", code).apply()
    return code
}

private fun lookup(code: String): Friend? {
    val text = http("GET", DB.trimEnd('/') + "/u/" + code + ".json")
    if (text.trim() == "null") return null
    val o = JSONObject(text)
    return Friend(o.optString("n"), o.optString("ip"), o.optString("b"), o.optString("s"))
}

private fun copyText(context: Context, text: String) {
    val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
    clipboard.setPrimaryClip(ClipData.newPlainText("BlockNest", text))
    Toast.makeText(context, "Copied", Toast.LENGTH_SHORT).show()
}

@Composable
private fun MenuButton(text: String, enabled: Boolean = true, onClick: () -> Unit) {
    Button(
        onClick = onClick,
        enabled = enabled,
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(10.dp),
        colors = ButtonDefaults.buttonColors(containerColor = Color(0xE610142C), contentColor = Color.White)
    ) { Text(text) }
}

@Composable
fun BlockNestProfile(onSwitchAccount: () -> Unit, onClose: () -> Unit, modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val prefs = remember { context.getSharedPreferences("blocknest", Context.MODE_PRIVATE) }
    val current by AccountsManager.currentAccountFlow.collectAsStateWithLifecycle()
    val account = current
    val name = account?.username ?: "Player"
    var bio by remember { mutableStateOf(prefs.getString("bio", "") ?: "") }
    var myIp by remember { mutableStateOf(prefs.getString("myIp", "") ?: "") }
    var myCode by remember { mutableStateOf(prefs.getString("code", "") ?: "") }
    var status by remember { mutableStateOf(if (online) "" else "Online friends are not set up yet") }
    var editing by remember { mutableStateOf(false) }

    LaunchedEffect(account, myIp, bio) {
        if (online) runCatching {
            withContext(Dispatchers.IO) {
                val bytes = account?.let { runCatching { AccountSkinStore.currentSkin(it)?.bytes }.getOrNull() }
                val skin = bytes?.takeIf { it.size < 30000 }?.let { Base64.encodeToString(it, Base64.NO_WRAP) } ?: ""
                publish(context, name, myIp, bio, skin)
            }
        }
            .onSuccess { myCode = it; status = "" }
            .onFailure { status = "Connection failed" }
    }

    Dialog(onDismissRequest = onClose, properties = DialogProperties(usePlatformDefaultWidth = false, decorFitsSystemWindows = false)) {
    Surface(modifier = Modifier.fillMaxSize(), color = Color(0xEB140A2D), contentColor = Color.White) {
        Row(modifier = Modifier.fillMaxSize().padding(12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Column(modifier = Modifier.width(160.dp).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text("PROFILE", style = MaterialTheme.typography.titleLarge)
                Button(onClick = {}, modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(10.dp), colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF5FE1F5), contentColor = Color(0xFF06283D))) { Text("Overview") }
                MenuButton("Edit profile") { editing = true }
                MenuButton("Switch account") { onSwitchAccount() }
            }
            // karakter 3D utuh di atas alas bercahaya
            Box(modifier = Modifier.weight(1f).fillMaxHeight()) {
                Surface(modifier = Modifier.align(Alignment.BottomCenter).padding(bottom = 6.dp).width(190.dp).height(30.dp), color = Color(0x665FE1F5), shape = RoundedCornerShape(50)) {}
                BlockNestModel(modifier = Modifier.fillMaxSize().padding(bottom = 16.dp))
            }
            Column(modifier = Modifier.width(260.dp).fillMaxHeight(), horizontalAlignment = Alignment.End) {
                TextButton(onClick = onClose) { Text("✕", color = Color.White, style = MaterialTheme.typography.titleLarge) }
            Surface(modifier = Modifier.fillMaxWidth().weight(1f), color = Color(0xE610142C), contentColor = Color.White, shape = RoundedCornerShape(18.dp)) {
                Column(modifier = Modifier.verticalScroll(rememberScrollState()).padding(14.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Text(name, style = MaterialTheme.typography.titleLarge)
                    Text(bio.ifBlank { "No bio" }, style = MaterialTheme.typography.bodySmall)
                    Text("MY CODE", style = MaterialTheme.typography.labelSmall)
                    Text(myCode.ifBlank { "-" }, style = MaterialTheme.typography.headlineSmall)
                    Text("MY SERVER", style = MaterialTheme.typography.labelSmall)
                    Text(myIp.ifBlank { "not set" })
                    if (status.isNotBlank()) Text(status, color = Color(0xFFFACC15), style = MaterialTheme.typography.bodySmall)
                    Button(enabled = myCode.isNotBlank(), onClick = { copyText(context, myCode) }, modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(10.dp), colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF5FE1F5), contentColor = Color(0xFF06283D))) { Text("Copy code") }
                }
            }
            }
        }
    }
    }

    if (editing) {
        var newBio by remember { mutableStateOf(bio) }
        var newIp by remember { mutableStateOf(myIp) }
        AlertDialog(
            onDismissRequest = { editing = false },
            title = { Text("Edit profile") },
            text = {
                Column(modifier = Modifier.verticalScroll(rememberScrollState())) {
                    OutlinedTextField(value = newBio, onValueChange = { newBio = it.take(80) }, label = { Text("Bio") }, singleLine = true)
                    OutlinedTextField(value = newIp, onValueChange = { newIp = it.trim().take(100) }, label = { Text("My server IP") }, singleLine = true)
                }
            },
            confirmButton = {
                Button(onClick = {
                    bio = newBio; myIp = newIp; editing = false
                    prefs.edit().putString("bio", bio).putString("myIp", myIp).apply()
                }) { Text("Save") }
            }
        )
    }
}

// panel teman di halaman utama, bisa dibuka dan ditutup
@Composable
fun BlockNestFriends(modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val prefs = remember { context.getSharedPreferences("blocknest", Context.MODE_PRIVATE) }
    var open by remember { mutableStateOf(true) }
    var codes by remember { mutableStateOf(prefs.getStringSet("friendCodes", emptySet())?.toSet() ?: emptySet()) }
    var friends by remember { mutableStateOf(mapOf<String, Friend>()) }
    var adding by remember { mutableStateOf(false) }
    var viewing by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(codes, open) {
        if (online && open) codes.forEach { code ->
            runCatching { withContext(Dispatchers.IO) { lookup(code) } }
                .onSuccess { if (it != null) friends = friends + (code to it) }
        }
    }
    fun saveCodes(set: Set<String>) {
        codes = set
        prefs.edit().putStringSet("friendCodes", set).apply()
    }

    // strip avatar di kanan atas; tidak menutupi kartu versi di bawahnya
    Box(modifier = modifier, contentAlignment = Alignment.TopEnd) {
        Surface(modifier = if (open) Modifier.width(76.dp).fillMaxHeight(0.68f) else Modifier.width(76.dp), color = Color(0x8010142C), contentColor = Color.White, shape = RoundedCornerShape(topStart = 14.dp, bottomStart = 14.dp)) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                if (open) Column(modifier = Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(top = 6.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Surface(onClick = { if (online) adding = true }, modifier = Modifier.size(40.dp), color = Color(0xFF5FE1F5), contentColor = Color(0xFF06283D), shape = RoundedCornerShape(8.dp)) {
                        Box(contentAlignment = Alignment.Center) { Text("+", style = MaterialTheme.typography.titleLarge) }
                    }
                    codes.sorted().forEach { code ->
                        val friendName = friends[code]?.first ?: code
                        Surface(onClick = { viewing = code }, modifier = Modifier.fillMaxWidth(), color = Color.Transparent, contentColor = Color.White) {
                            Column(horizontalAlignment = Alignment.CenterHorizontally, modifier = Modifier.padding(horizontal = 4.dp)) {
                                Surface(modifier = Modifier.size(40.dp), color = listOf(Color(0xFF5BA85B), Color(0xFFB86B4B), Color(0xFF7A6BC0), Color(0xFF3F9AA8))[code.first().code % 4], contentColor = Color.White, shape = RoundedCornerShape(8.dp)) {
                                    Box(contentAlignment = Alignment.Center) {
                                        val skin = friends[code]?.skin ?: ""
                                        val face = remember(skin) { faceOf(skin) }
                                        if (face != null) Image(bitmap = face.asImageBitmap(), contentDescription = null, filterQuality = FilterQuality.None, modifier = Modifier.fillMaxSize())
                                        else Text(friendName.take(1).uppercase(), style = MaterialTheme.typography.titleMedium)
                                    }
                                }
                                Text(friendName, style = MaterialTheme.typography.labelSmall, maxLines = 1)
                            }
                        }
                    }
                }
                Surface(onClick = { open = !open }, modifier = Modifier.fillMaxWidth().height(36.dp), color = Color(0x33FFFFFF), contentColor = Color.White) {
                    Box(contentAlignment = Alignment.Center) { Text(if (open) "›" else "‹", style = MaterialTheme.typography.titleLarge) }
                }
            }
        }
    }

    viewing?.let { code ->
        val friend = friends[code]
        AlertDialog(
            onDismissRequest = { viewing = null },
            title = { Text(friend?.first ?: code) },
            text = {
                Column(modifier = Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(friend?.third?.ifBlank { "No bio" } ?: "Not loaded")
                    Text("Server: " + (friend?.second?.ifBlank { "not set" } ?: "-"))
                    Text("Code: " + code)
                }
            },
            confirmButton = {
                Button(enabled = !friend?.second.isNullOrBlank(), onClick = { copyText(context, friend?.second ?: "") }) { Text("Copy IP") }
            },
            dismissButton = {
                TextButton(onClick = { saveCodes(codes - code); viewing = null }) { Text("Remove friend") }
            }
        )
    }
    if (adding) {
        var input by remember { mutableStateOf("") }
        AlertDialog(
            onDismissRequest = { adding = false },
            title = { Text("Add friend") },
            text = { OutlinedTextField(value = input, onValueChange = { input = it.take(9) }, label = { Text("Friend code") }, singleLine = true) },
            confirmButton = {
                Button(onClick = {
                    val raw = input.uppercase().filter { it.isLetterOrDigit() }
                    if (raw.length == 8) {
                        val code = raw.take(4) + "-" + raw.drop(4)
                        scope.launch {
                            val found = runCatching { withContext(Dispatchers.IO) { lookup(code) } }
                            if (found.getOrNull() != null) { saveCodes(codes + code); adding = false }
                            else Toast.makeText(context, if (found.isFailure) "Connection failed" else "Code not found", Toast.LENGTH_SHORT).show()
                        }
                    } else Toast.makeText(context, "Code has 8 characters", Toast.LENGTH_SHORT).show()
                }) { Text("Add") }
            }
        )
    }
}
'''
open(J + PKG + 'BlockNestProfile.kt', 'w', encoding='utf-8').write(kt.replace('__DB__', FIREBASE_DB_URL).replace('__KEY__', FIREBASE_API_KEY))

def dock(s):
    k = 'var showServers by remember { mutableStateOf(false) }\n'
    assert k in s
    s = s.replace(k, k + '    var showProfile by remember { mutableStateOf(false) }\n    androidx.activity.compose.BackHandler(enabled = showProfile) { showProfile = false }\n', 1)
    s = s.replace('showServers = false\n', 'showServers = false; showProfile = false\n')
    s = s.replace('showServers = true\n', 'showServers = true; showProfile = false\n')
    s = s.replace('inLauncherScreen && !showServers', 'inLauncherScreen && !showServers && !showProfile')
    k = 'if (showServers) BlockNestServerList(Modifier.fillMaxSize())\n'
    assert k in s
    s = s.replace(k, k + '''                if (showProfile) BlockNestProfile(
                    onClose = { showProfile = false },
                    onSwitchAccount = {
                        showProfile = false
                        screenBackStackModel.mainScreen.navigateTo(
                            screenKey = NestedNavKey.AccountManager(com.movtery.zalithlauncher.ui.screens.content.FirstLoginMenu.NONE),
                            useClassEquality = true
                        )
                    },
                    modifier = Modifier.fillMaxSize()
                )
''', 1)
    return s

edit(PKG + 'MainScreen.kt', dock)

# favorit: bintang di daftar server, favorit muncul paling atas
def favorites(s):
    s, n = re.subn(r'( *)items\(servers\) \{ server ->\n', lambda m: m[1] + 'items((if (page == 0 && query.isBlank()) favs.map { val p = it.split("|"); BnServer(p[0], "Favorite", null, p[1], null) } else emptyList<BnServer>()).let { top -> top + servers.filterNot { s -> top.any { it.address == s.address } } }) { server ->\n', s)
    assert n == 1, n
    s, n = re.subn(r'( *)Button\(onClick = \{\n( *)val clipboard', lambda m: m[1] + '''TextButton(onClick = {
val entry = server.name.replace("|", "") + "|" + server.address
val old = favs.filterNot { it.substringAfter("|") == server.address }.toSet()
favs = if (old.size == favs.size) old + entry else old
prefs.edit().putStringSet("favs", favs).apply()
}) { Text(if (favs.any { it.substringAfter("|") == server.address }) "★" else "☆", color = Color(0xFFFACC15), style = MaterialTheme.typography.titleLarge) }
''' + m[0], s)
    assert n == 1, n
    s, n = re.subn(r'( *)var text by remember', lambda m: m[1] + 'val prefs = remember { context.getSharedPreferences("blocknest", Context.MODE_PRIVATE) }\n' + m[1] + 'var favs by remember { mutableStateOf<Set<String>>(prefs.getStringSet("favs", emptySet())?.toSet() ?: emptySet()) }\n' + m[0], s)
    assert n == 1, n
    return s

edit(PKG + 'BlockNestServerList.kt', favorites)

# tampilan menu bawah: kapsul membulat, tombol aktif berwarna cyan
def bright_dock(s):
    def rep(a, b):
        nonlocal s
        assert s.count(a) == 1, (a, s.count(a))
        s = s.replace(a, b)
    rep('modifier = Modifier.fillMaxWidth().height(56.dp),',
        'modifier = Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 6.dp).height(56.dp), shape = androidx.compose.foundation.shape.RoundedCornerShape(28.dp),')
    rep('val color = if (selected) Color(0xFF4D96FF) else onCardColor()',
        'val color = if (selected) Color(0xFF06283D) else onCardColor()')
    rep('modifier = Modifier.weight(1f).fillMaxHeight().clickable(onClick = onClick),',
        'modifier = Modifier.weight(1f).fillMaxHeight().padding(4.dp).clip(androidx.compose.foundation.shape.RoundedCornerShape(24.dp)).background(if (selected) Color(0xFF5FE1F5) else Color.Transparent).clickable(onClick = onClick),')
    # taruh sebelum import pertama, bukan di dalam komentar lisensi
    imports = ['import androidx.compose.foundation.background', 'import androidx.compose.foundation.layout.padding', 'import androidx.compose.ui.draw.clip']
    add = ''.join(i + '\n' for i in imports if '\n' + i + '\n' not in s)
    at = s.index('\nimport ') + 1
    return s[:at] + add + s[at:]

edit(PKG + 'MainScreen.kt', bright_dock)

# pasang latar Natal baru, sekali saja
# penanda mengikuti isi bg.jpg: gambar diganti = otomatis terpasang lagi
import hashlib, os
if os.path.exists('bg.jpg'):
    bg_mark = '"bg_' + hashlib.md5(open('bg.jpg', 'rb').read()).hexdigest()[:8] + '"'
    def new_bg(s):
        assert '"bg_done"' in s
        return s.replace('"bg_done"', bg_mark)
    edit('path/PathManager.kt', new_bg)

# salju tertiup angin di halaman utama
snow_kt = '''package com.movtery.zalithlauncher.ui.screens.main

import androidx.compose.foundation.Canvas
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import kotlin.math.sin
import kotlin.random.Random

private class Flake(val x: Float, val y: Float, val speed: Float, val size: Float, val phase: Float)

@Composable
fun BlockNestSnow(modifier: Modifier = Modifier) {
    val flakes = remember { List(90) { Flake(Random.nextFloat(), Random.nextFloat(), 0.04f + Random.nextFloat() * 0.08f, 1.5f + Random.nextFloat() * 2.5f, Random.nextFloat() * 6.28f) } }
    var time by remember { mutableFloatStateOf(0f) }
    LaunchedEffect(Unit) {
        val start = withFrameNanos { it }
        while (true) withFrameNanos { time = (it - start) / 1_000_000_000f }
    }
    // Canvas tidak menangkap sentuhan, jadi tombol tetap bisa ditekan
    Canvas(modifier = modifier) {
        val wind = 0.06f * time + 0.025f * sin(time * 0.5f)
        flakes.forEach { f ->
            val y = (f.y + f.speed * time) % 1f
            val x = (f.x + wind * (0.5f + f.speed * 6f) + 0.01f * sin(time * 2f + f.phase)) % 1f
            val s = f.size * density
            drawRect(Color.White.copy(alpha = 0.85f), Offset((if (x < 0f) x + 1f else x) * size.width, y * size.height), Size(s, s))
        }
    }
}
'''
open(J + PKG + 'BlockNestSnow.kt', 'w', encoding='utf-8').write(snow_kt)

def snow(s):
    k = 'if (showServers) BlockNestServerList(Modifier.fillMaxSize())\n'
    assert s.count(k) == 1
    return s.replace(k, k + '                if (inLauncherScreen && !showServers && !showProfile) BlockNestSnow(Modifier.fillMaxSize())\n')

edit(PKG + 'MainScreen.kt', snow)

# panel teman di halaman utama
def friends_panel(s):
    k = 'if (showServers) BlockNestServerList(Modifier.fillMaxSize())\n'
    assert s.count(k) == 1
    return s.replace(k, k + '                if (inLauncherScreen && !showServers && !showProfile) BlockNestFriends(Modifier.fillMaxSize())\n')

edit(PKG + 'MainScreen.kt', friends_panel)

# buka karakter 3D halaman utama supaya bisa dipakai di Profile
def model(s):
    assert 'private fun PetModelContent(' in s
    return s + '''
@Composable
fun BlockNestModel(modifier: Modifier = Modifier) {
    PetModelContent(dockedSide = ActionMenuSide.END, modifier = modifier)
}
'''

edit('ui/screens/content/LauncherScreen.kt', model)
