# Проверка ядра отдельно от интерфейса. Положи в папку Python и запусти (Run).
import pmguilib

u = pmguilib.UserData.new()
u.add_task("A", 1)
u.add_task("B", 2)
print("задачи:", [(t.name, t.reward) for t in u.list_tasks()])

u.add_penalty("P1", 1)
u.add_penalty("P2", 2)
print("штрафы:", [(p.name, getattr(p, "price", getattr(p, "points", None))) for p in u.penalties])

u.add_task("C", 5)
u.change_task(2)
print("поинты после задачи C:", u.points)
for p in range(len(u.penalties)):
    u.penalty(p)
print("поинты после обоих штрафов (5 - 1 - 2 = 2):", u.points)
u.penalty(1)
print("после ещё одного штрафа 2 (ожидаем 0):", u.points)
u.penalty(1)
print("после штрафа 2 при нуле (ожидаем 0, а не минус):", u.points)
