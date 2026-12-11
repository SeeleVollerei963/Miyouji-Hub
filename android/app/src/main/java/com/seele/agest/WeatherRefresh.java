package com.seele.agest;

import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.Resources;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.NetworkRequest;
import android.os.Handler;
import android.os.Looper;
import android.widget.ImageView;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.lang.ref.WeakReference;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * 实时天气：立即刷新 + 3 分钟轮询 + 网络恢复重试 + 前台恢复刷新。
 * 顶部天气芯片的图标与文字都由这里统一更新，天气弹窗打开时也会主动拉一次。
 */
public final class WeatherRefresh {
    private static final long POLL_MS = 2 * 60 * 1000L;
    private static final long RETRY_MS = 60 * 1000L;
    private static final long MIN_GAP_MS = 20 * 1000L;

    private static WeakReference<Activity> ref;
    private static final Handler main = new Handler(Looper.getMainLooper());
    private static boolean started;
    private static boolean fetching;
    private static long lastFetchAt;
    private static Runnable pendingAfter;

    public static void attach(Activity activity) {
        ref = new WeakReference<>(activity);
        ensureStarted(activity);
        main.removeCallbacks(pollTask);
        main.post(pollTask);
        refresh(activity, true, null);
    }

    /** Activity.onResume 调用：只要超过 20 秒就再拉一次，保证回到前台是新鲜数据。 */
    public static void onResume(Activity activity) {
        ref = new WeakReference<>(activity);
        ensureStarted(activity);
        refresh(activity, false, null);
    }

    public static void refreshNow(Activity activity, Runnable after) {
        ref = new WeakReference<>(activity);
        refresh(activity, true, after);
    }

    private static void ensureStarted(Activity activity) {
        if (started) return;
        started = true;
        try {
            ConnectivityManager cm = (ConnectivityManager) activity.getSystemService(Context.CONNECTIVITY_SERVICE);
            if (cm != null) {
                NetworkRequest req = new NetworkRequest.Builder()
                        .addCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
                        .build();
                cm.registerNetworkCallback(req, new ConnectivityManager.NetworkCallback() {
                    @Override public void onAvailable(Network network) {
                        Activity a = ref.get();
                        if (a != null) refresh(a, true, null);
                    }
                });
            }
        } catch (Throwable ignored) {
        }
    }

    private static final Runnable pollTask = new Runnable() {
        @Override public void run() {
            Activity a = ref.get();
            if (a != null) refresh(a, false, null);
            main.postDelayed(this, POLL_MS);
        }
    };

    private static void refresh(final Activity activity, boolean force, Runnable after) {
        if (activity == null) return;
        long now = System.currentTimeMillis();
        if (!force && now - lastFetchAt < MIN_GAP_MS) {
            if (after != null) after.run();
            return;
        }
        // 中枢 20 分钟内下发过天气：直接用它，避免两端数字不一致。
        try {
            SharedPreferences sp0 = activity.getSharedPreferences("seele", 0);
            long hubAt = sp0.getLong("weather_hub_at", 0L);
            // 只有协议 v2 才有中枢下发天气；v1 中枢继续本地拉取。
            int hubProto = sp0.getInt("hub_proto", 0);
            if (hubProto >= 2 && hubAt > 0 && now - hubAt < 20 * 60 * 1000L) {
                applyTo(activity);
                if (after != null) after.run();
                return;
            }
        } catch (Throwable ignored) {
        }
        if (fetching) {
            pendingAfter = after;
            return;
        }
        fetching = true;
        lastFetchAt = now;
        pendingAfter = after;
        SharedPreferences sp = activity.getSharedPreferences("seele", 0);
        String city = sp.getString("weather_city", "兰州");
        if (city == null || city.trim().isEmpty()) city = "兰州";
        final String place = city.trim();
        final Context app = activity.getApplicationContext();
        Thread t = new Thread(() -> {
            // 与 PC 端（MSN 天气）对齐：优先 prefs.weather_coords（同点），其次城市名。
            Report report = null;
            String coords = sp.getString("weather_coords", "");
            if (coords != null && coords.contains(",")) {
                try {
                    String[] p2 = coords.split(",");
                    report = fetchOpenMeteoAt(Double.parseDouble(p2[0].trim()), Double.parseDouble(p2[1].trim()));
                } catch (Throwable ignored) { }
            }
            if (report == null) report = fetchOpenMeteo(app, place);
            if (report == null) report = fetch(place);   // wttr.in 兜底
            final Report r = report;
            main.post(() -> {
                fetching = false;
                long ts = System.currentTimeMillis();
                if (r != null) {
                    apply(app, place, r, ts);
                }
                Runnable cb = pendingAfter;
                pendingAfter = null;
                Activity a = ref.get();
                if (a != null) applyTo(a);
                if (cb != null) cb.run();
                if (r == null) {
                    main.postDelayed(() -> {
                        Activity a2 = ref.get();
                        if (a2 != null) refresh(a2, true, null);
                    }, RETRY_MS);
                }
            });
        }, "seele-weather");
        t.setDaemon(true);
        t.start();
    }

    /** 把结果写进 prefs（城市/温度/描述/图标/时间），供主界面与弹窗共用。 */
    private static void apply(Context app, String place, Report r, long ts) {
        SharedPreferences sp = app.getSharedPreferences("seele", 0);
        String summary = place + " " + r.desc + " " + r.temp + "°C";
        sp.edit()
                .putString("weather_summary", summary)
                .putString("weather_desc", r.desc)
                .putString("weather_temp", r.temp)
                .putInt("weather_icon", r.icon)
                .putLong("weather_at", ts)
                .putString("weather_code", r.code)
                .apply();
        String line = r.desc + " " + r.temp + "°C";
        DiagLog.INSTANCE.log("weather", "refresh " + summary + " icon=" + iconNameByRes(r.icon));
        // 语音/气泡里的实时摘要也保持新鲜
        sp.edit().putString("weather_line", line).apply();
    }

    public static void applyTo(Activity a) {
        try {
            SharedPreferences sp = a.getSharedPreferences("seele", 0);
            String summary = sp.getString("weather_summary", "");
            // 主界面只显示「条件 温度」，城市名留在数据里给弹窗用。
            String city = sp.getString("weather_city", "");
            if (!city.isEmpty() && summary.startsWith(city)) summary = summary.substring(city.length()).trim();
            int textId = a.getResources().getIdentifier("tvWeatherStatus", "id", a.getPackageName());
            if (textId != 0) {
                TextView tv = a.findViewById(textId);
                if (tv != null) tv.setText(summary);
            }
            int iconId = a.getResources().getIdentifier("weatherIcon", "id", a.getPackageName());
            int res = sp.getInt("weather_icon", 0);
            if (iconId != 0 && res != 0) {
                ImageView iv = a.findViewById(iconId);
                if (iv != null) {
                    try { iv.setImageResource(res); } catch (Throwable ignored) {}
                }
            }
        } catch (Throwable ignored) {
        }
    }

    private static String iconNameByRes(int res) {
        if (res == 0) return "unknown";
        try {
            Resources r = null;
            if (ref != null && ref.get() != null) r = ref.get().getResources();
            return r == null ? String.valueOf(res) : r.getResourceEntryName(res);
        } catch (Throwable e) {
            return String.valueOf(res);
        }
    }

    public static String statusLine(Context context) {
        SharedPreferences sp = context.getSharedPreferences("seele", 0);
        String desc = sp.getString("weather_desc", "");
        String temp = sp.getString("weather_temp", "");
        long at = sp.getLong("weather_at", 0);
        String when = "";
        if (at > 0) {
            when = new SimpleDateFormat("HH:mm", Locale.CHINA).format(new Date(at));
        }
        if (desc.isEmpty() && temp.isEmpty()) return "还没有天气数据";
        return desc + " " + temp + "°C" + (when.isEmpty() ? "" : " · " + when + " 更新");
    }

    /** 按经纬度直接取 Open-Meteo 当前天气（用于与 PC 同点对齐）。 */
    private static Report fetchOpenMeteoAt(double lat, double lon) {
        try {
            String u = "https://api.open-meteo.com/v1/forecast?latitude=" + lat + "&longitude=" + lon
                    + "&current=temperature_2m,weather_code&timezone=auto";
            String body = get(u);
            if (body == null) return null;
            JSONObject root = new JSONObject(body);
            JSONObject cur = root.optJSONObject("current");
            if (cur == null) return null;
            double t = cur.optDouble("temperature_2m", Double.NaN);
            int code = cur.optInt("weather_code", -1);
            if (Double.isNaN(t) || code < 0) return null;
            return new Report(String.valueOf(Math.round(t)), String.valueOf(code), zhWmo(code), iconWmo(code));
        } catch (Throwable e) {
            return null;
        }
    }
    // Open-Meteo：免费、免 key、按经纬度取 current_weather，比 wttr.in 的小城市近似值准。
    private static Report fetchOpenMeteo(Context app, String city) {
        try {
            double lat, lon;
            SharedPreferences sp = app.getSharedPreferences("seele", 0);
            Geo geo = geocode(city);
            if (geo == null) {
                // “天水市清水县”这类三级名 geocode 常查不到：降级到“清水县”再“天水市”。
                java.util.List<String> cands = new java.util.ArrayList<>();
                int cut = city.lastIndexOf("市");
                if (cut > 0 && cut < city.length() - 1) cands.add(city.substring(cut + 1));
                if (cut > 0) cands.add(city.substring(0, cut + 1));
                for (String cand : cands) {
                    if (cand.isEmpty()) continue;
                    geo = geocode(cand);
                    if (geo != null) break;
                }
            }
            if (geo == null) return null;
            lat = geo.lat; lon = geo.lon;
            String u = "https://api.open-meteo.com/v1/forecast?latitude=" + lat + "&longitude=" + lon
                    + "&current=temperature_2m,weather_code&timezone=auto";
            String body = get(u);
            if (body == null) return null;
            JSONObject root = new JSONObject(body);
            JSONObject cur = root.optJSONObject("current");
            if (cur == null) return null;
            double tempC = cur.optDouble("temperature_2m", Double.NaN);
            int code = cur.optInt("weather_code", -1);
            if (Double.isNaN(tempC) || code < 0) return null;
            String temp = String.valueOf(Math.round(tempC));
            String desc = zhWmo(code);
            return new Report(temp, String.valueOf(code), desc, iconWmo(code));
        } catch (Throwable e) {
            return null;
        }
    }

    private static final class Geo { final double lat, lon; Geo(double a, double b) { lat = a; lon = b; } }

    private static Geo geocode(String city) {
        try {
            String u = "https://geocoding-api.open-meteo.com/v1/search?name=" + URLEncoder.encode(city, "UTF-8")
                    + "&count=1&language=zh&format=json";
            String body = get(u);
            if (body == null) return null;
            JSONObject root = new JSONObject(body);
            JSONArray arr = root.optJSONArray("results");
            if (arr == null || arr.length() == 0) return null;
            JSONObject r = arr.getJSONObject(0);
            return new Geo(r.getDouble("latitude"), r.getDouble("longitude"));
        } catch (Throwable e) {
            return null;
        }
    }

    private static String get(String url) {
        HttpURLConnection c = null;
        try {
            c = (HttpURLConnection) new URL(url).openConnection();
            c.setConnectTimeout(8000);
            c.setReadTimeout(8000);
            c.setRequestProperty("User-Agent", "SeeleAgest/1.0");
            if (c.getResponseCode() != 200) return null;
            BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream(), "UTF-8"));
            StringBuilder sb = new StringBuilder();
            String line;
            while ((line = r.readLine()) != null) sb.append(line);
            r.close();
            return sb.toString();
        } catch (Throwable e) {
            return null;
        } finally {
            if (c != null) c.disconnect();
        }
    }

    /** WMO weather_code → 中文描述。 */
    private static String zhWmo(int code) {
        if (code == 0) return "晴";
        if (code == 1) return "晴间多云";
        if (code == 2) return "多云";
        if (code == 3) return "阴";
        if (code == 45 || code == 48) return "雾";
        if (code >= 51 && code <= 57) return "毛毛雨";
        if (code == 61) return "小雨";
        if (code == 63) return "中雨";
        if (code == 65) return "大雨";
        if (code == 66 || code == 67) return "冻雨";
        if (code == 71) return "小雪";
        if (code == 73) return "中雪";
        if (code == 75) return "大雪";
        if (code == 77) return "雪粒";
        if (code >= 80 && code <= 82) return "阵雨";
        if (code == 85 || code == 86) return "阵雪";
        if (code == 95) return "雷阵雨";
        if (code == 96 || code == 99) return "雷暴冰雹";
        return "未知";
    }

    /** WMO weather_code → 图标。 */
    private static int iconWmo(int code) {
        if (code == 0 || code == 1) return R.drawable.ic_weather_sun;
        if (code == 2) return R.drawable.ic_weather_cloud;
        if (code == 3) return R.drawable.ic_weather_cloud;
        if (code == 45 || code == 48) return R.drawable.ic_weather_fog;
        if ((code >= 51 && code <= 67) || (code >= 80 && code <= 82)) return R.drawable.ic_weather_rain;
        if ((code >= 71 && code <= 77) || code == 85 || code == 86) return R.drawable.ic_weather_snow;
        if (code >= 95) return R.drawable.ic_weather_thunder;
        return R.drawable.ic_weather_cloud;
    }
    private static Report fetch(String city) {
        HttpURLConnection c = null;
        try {
            String q = URLEncoder.encode(city, "UTF-8").replace("+", "%20");
            URL url = new URL("https://wttr.in/" + q + "?format=j1&lang=zh");
            c = (HttpURLConnection) url.openConnection();
            c.setConnectTimeout(8000);
            c.setReadTimeout(8000);
            c.setRequestProperty("User-Agent", "SeeleAgest/1.0");
            if (c.getResponseCode() != 200) return null;
            BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream(), "UTF-8"));
            StringBuilder sb = new StringBuilder();
            String line;
            while ((line = r.readLine()) != null) sb.append(line);
            r.close();
            JSONObject root = new JSONObject(sb.toString());
            JSONArray cur = root.optJSONArray("current_condition");
            if (cur == null || cur.length() == 0) return null;
            JSONObject now = cur.getJSONObject(0);
            String temp = now.optString("temp_C", "");
            if (temp.isEmpty()) return null;
            String code = now.optString("weatherCode", "");
            String en = "";
            JSONArray descArr = now.optJSONArray("weatherDesc");
            if (descArr != null && descArr.length() > 0) {
                en = descArr.getJSONObject(0).optString("value", "");
            }
            return new Report(temp, code, zh(en), iconFor(code, en));
        } catch (Throwable e) {
            return null;
        } finally {
            if (c != null) c.disconnect();
        }
    }

    private static int iconFor(String code, String en) {
        try {
            String d = en.toLowerCase(Locale.ROOT);
            if (d.contains("thunder")) return R.drawable.ic_weather_thunder;
            if (d.contains("snow") || d.contains("sleet") || d.contains("blizzard")) return R.drawable.ic_weather_snow;
            if (d.contains("rain") || d.contains("drizzle") || d.contains("shower")) return R.drawable.ic_weather_rain;
            if (d.contains("fog") || d.contains("mist") || d.contains("haze")) return R.drawable.ic_weather_fog;
            if (d.contains("sunny") || d.contains("clear")) return R.drawable.ic_weather_sun;
        } catch (Throwable ignored) {
        }
        int c;
        try {
            c = Integer.parseInt(code);
        } catch (Throwable e) {
            return R.drawable.ic_weather_cloud;
        }
        if (c == 113) return R.drawable.ic_weather_sun;
        if (c == 143 || c == 248 || c == 260) return R.drawable.ic_weather_fog;
        if (c == 200 || c == 386 || c == 389 || c == 392 || c == 395) return R.drawable.ic_weather_thunder;
        if ((c >= 179 && c <= 230) || (c >= 320 && c <= 338) || c == 368 || c == 371) return R.drawable.ic_weather_snow;
        if ((c >= 176 && c <= 185) || (c >= 263 && c <= 314) || (c >= 353 && c <= 359)) return R.drawable.ic_weather_rain;
        return R.drawable.ic_weather_cloud;
    }

    private static String zh(String desc) {
        String d = desc.toLowerCase(Locale.ROOT);
        if (d.contains("thunder")) return "雷阵雨";
        if (d.contains("freezing")) return "冻雨";
        if (d.contains("sleet")) return "雨夹雪";
        if (d.contains("heavy snow")) return "大雪";
        if (d.contains("light snow") || d.contains("patchy snow")) return "小雪";
        if (d.contains("snow")) return "雪";
        if (d.contains("heavy rain")) return "大雨";
        if (d.contains("moderate rain")) return "中雨";
        if (d.contains("light rain") || d.contains("patchy rain")) return "小雨";
        if (d.contains("drizzle")) return "毛毛雨";
        if (d.contains("overcast")) return "阴";
        if (d.contains("fog")) return "雾";
        if (d.contains("mist")) return "薄雾";
        if (d.contains("haze")) return "霾";
        if (d.contains("partly cloudy")) return "多云";
        if (d.contains("cloudy")) return "多云";
        if (d.contains("sunny") || d.contains("clear")) return "晴";
        return desc.isEmpty() ? "未知" : desc;
    }

    private static final class Report {
        final String temp;
        final String code;
        final String desc;
        final int icon;

        Report(String temp, String code, String desc, int icon) {
            this.temp = temp;
            this.code = code;
            this.desc = desc;
            this.icon = icon;
        }
    }
}

