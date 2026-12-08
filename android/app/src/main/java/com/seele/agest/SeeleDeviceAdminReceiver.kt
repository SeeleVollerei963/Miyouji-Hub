package com.seele.agest

import android.app.admin.DeviceAdminReceiver
import android.content.Context
import android.content.Intent
import android.widget.Toast

class SeeleDeviceAdminReceiver : DeviceAdminReceiver() {
    override fun onEnabled(context: Context, intent: Intent) {
        SeeleToast.makeText(context, "希儿 已获得设备管理权限", Toast.LENGTH_SHORT).show()
    }

    override fun onDisabled(context: Context, intent: Intent) {
        SeeleToast.makeText(context, "希儿 设备管理权限已关闭", Toast.LENGTH_SHORT).show()
    }
}
