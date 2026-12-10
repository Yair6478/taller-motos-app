package com.example.tallermotos.navigation

sealed class Screen(val route: String) {
    object Login : Screen("loginScreen")
    object Home : Screen("homeScreen")
    object Citas : Screen("citasScreen")
    object NuevaCita : Screen("nuevaCitaScreen")
    object Servicios : Screen("serviciosScreen")
    object DetalleServicio : Screen("detalleServicioScreen")
    object Perfil : Screen("perfilScreen")

    companion object {
        fun getScreenFromRoute(route: String): Screen {
            return when(route) {
                "loginScreen" -> Login
                "homeScreen" -> Home
                "citasScreen" -> Citas
                "nuevaCitaScreen" -> NuevaCita
                "serviciosScreen" -> Servicios
                "detalleServicioScreen" -> DetalleServicio
                "perfilScreen" -> Perfil
                else -> Login
            }
        }
    }
} 