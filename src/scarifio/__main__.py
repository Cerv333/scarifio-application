from scarifio import WorkNode
from .model import WorkContext, NodeType


def run():
    work_node = WorkNode.get_by_id(3)
    print(work_node)
    print(work_node.parent)


    print('BAGR')

    # work_context = WorkContext.get_by_id(1)
    # print(work_context)
    # print(work_context.title)
    # print(work_context.is_commercial)
    #
    # work_context.title = 'Test edit title'
    # print(work_context.save())

    # new_wc = WorkContext()
    # new_wc.is_commercial = True
    # new_wc.title = 'Test new 4'
    # new_wc.save()
    #
    # print(new_wc)
    # print(new_wc.id)
    # print(new_wc.title)
    #
    # new_wc.title = 'Test new 4 - edited'
    # new_wc.save()
    #
    # new_wc.save()


if __name__ == "__main__":
    run()