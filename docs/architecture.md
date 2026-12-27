# Architecture
main.py -> core/app.py -> ui/cp_login_frame.py (Cerberus Perimeter + gate) -> ui/widgets/carga/cv_loading_frame.py (Cerberus Veil) -> ui/dashboard_frame.py (Genesis/PNX/XNX/CPX/KERNEL)
Guardia: core/sistema/scs_guardia.py. Efectos: ui/widgets/efectos/scs_fx_phantom.py + marco_pantalla.py. Auth: core/auth_manager.py + roles_db, kernel core/ia/cpx_kernel_scs.py.
